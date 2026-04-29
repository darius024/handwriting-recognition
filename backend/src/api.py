"""
REST API Server for Handwriting Recognition

Flask-based API that bridges the C# frontend with the Python ML backend.

Endpoints:
    POST /api/samples/upload     - Upload handwriting samples for a user
    POST /api/train              - Start training for a user
    GET  /api/train/status       - Get training status
    POST /api/predict            - Predict character from image
    POST /api/predict/text       - Predict text from image with multiple chars
    GET  /api/users              - List available user profiles
    GET  /api/models             - List trained models

Author: HandwritingML Contributors
"""

import os
import io
import re
import json
import base64
import binascii
import shutil
import threading
import traceback
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

import cv2
import numpy as np
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

# Import our modules
from .dataset_generator import DatasetGenerator, normalize_label
from .train import train as train_model
from .inference import HandwritingRecognizer, segment_characters
from .text_to_handwriting import HandwritingGenerator
from .config import BACKEND_ROOT, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR


# =============================================================================
# FLASK APP SETUP
# =============================================================================

app = Flask(__name__)

# CORS: by default we restrict origins to localhost. Operators that need to
# expose the API to a different origin can set the ``HANDWRITING_CORS_ORIGINS``
# environment variable to a comma-separated list (or ``*`` to disable the
# allow-list entirely).
_cors_origins_env = os.environ.get('HANDWRITING_CORS_ORIGINS')
if _cors_origins_env is None:
    _cors_origins = [
        'http://localhost',
        'http://127.0.0.1',
        'http://localhost:5000',
        'http://127.0.0.1:5000',
    ]
elif _cors_origins_env.strip() == '*':
    _cors_origins = '*'
else:
    _cors_origins = [
        origin.strip()
        for origin in _cors_origins_env.split(',')
        if origin.strip()
    ]
CORS(app, resources={r'/api/*': {'origins': _cors_origins}})

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload
app.config['JSON_SORT_KEYS'] = False

# Per-image cap for ``decode_base64_image`` — protects against memory
# exhaustion when a client sends a base64 payload that is small over the wire
# but expands into a huge raw image. Tunable via env var for test harnesses.
_MAX_DECODED_IMAGE_BYTES = int(
    os.environ.get('HANDWRITING_MAX_IMAGE_BYTES', 10 * 1024 * 1024)
)


# =============================================================================
# GLOBAL STATE
# =============================================================================
#
# The Flask development server is single-process but multi-threaded, and any
# production WSGI server (gunicorn ``--threads``, waitress, etc.) is also
# multi-threaded. Both global tables below are mutated from request handlers
# *and* from a background training thread, so every read/write goes through
# a lock to keep them consistent.

_training_status_lock = threading.Lock()
_recognizers_lock = threading.Lock()

# Training status tracking — keyed by username.
training_status: Dict[str, Dict[str, Any]] = {}

# Loaded recognizers cache — keyed by username.
recognizers: Dict[str, HandwritingRecognizer] = {}


def _set_training_status(username: str, status: Dict[str, Any]) -> None:
    """Atomically replace the status entry for ``username``."""
    with _training_status_lock:
        training_status[username] = status


def _update_training_status(username: str, updates: Dict[str, Any]) -> None:
    """Atomically merge ``updates`` into the existing status entry."""
    with _training_status_lock:
        if username in training_status:
            training_status[username].update(updates)
        else:
            training_status[username] = dict(updates)


def _get_training_status(username: str) -> Optional[Dict[str, Any]]:
    """Return a defensive copy of the status entry, or ``None``."""
    with _training_status_lock:
        entry = training_status.get(username)
        return dict(entry) if entry is not None else None


def _invalidate_recognizer(username: str) -> None:
    """Drop a cached recognizer (e.g. after retraining)."""
    with _recognizers_lock:
        recognizers.pop(username, None)


# =============================================================================
# INPUT VALIDATION
# =============================================================================

# Usernames must be safe to use as filesystem path components on every OS we
# target (macOS, Linux, Windows). The pattern is intentionally narrow: letters,
# digits, spaces, dashes and underscores, between 1 and 64 characters.
_USERNAME_PATTERN = re.compile(r'^[A-Za-z0-9 _-]{1,64}$')


def validate_username(username: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a username for safety as a filesystem path component.

    Returns ``(is_valid, error_message)``. ``error_message`` is ``None`` when
    the username is acceptable.
    """
    if username is None or not isinstance(username, str):
        return False, 'Username is required'
    stripped = username.strip()
    if not stripped:
        return False, 'Username is required'
    if not _USERNAME_PATTERN.fullmatch(stripped):
        return False, (
            'Username must be 1-64 characters and contain only letters, '
            'digits, spaces, dashes and underscores'
        )
    return True, None


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def get_user_raw_dir(username: str) -> Path:
    """Get the raw data directory for a user."""
    return RAW_DATA_DIR / username


def get_user_dataset_dir(username: str) -> Path:
    """Get the processed dataset directory for a user."""
    return PROCESSED_DATA_DIR / f"{username}_dataset"


def get_user_model_dir(username: str) -> Path:
    """Get the model directory for a user."""
    return MODELS_DIR / f"{username}_model"


def decode_base64_image(base64_string: str) -> np.ndarray:
    """Decode a base64 image string to a numpy array.

    Raises:
        ValueError: if the payload is missing, malformed, larger than
            :data:`_MAX_DECODED_IMAGE_BYTES`, or cannot be decoded as an image.
    """
    if not base64_string or not isinstance(base64_string, str):
        raise ValueError('Image payload is required')

    # Remove data URL prefix if present
    if ',' in base64_string:
        base64_string = base64_string.split(',', 1)[1]

    try:
        image_bytes = base64.b64decode(base64_string, validate=False)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f'Invalid base64 image payload: {exc}') from exc

    if len(image_bytes) > _MAX_DECODED_IMAGE_BYTES:
        raise ValueError(
            f'Image payload exceeds the {_MAX_DECODED_IMAGE_BYTES}-byte limit'
        )

    image_bytes_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(image_bytes_array, cv2.IMREAD_UNCHANGED)
    if image is None:
        raise ValueError('Could not decode image bytes')

    return image


def save_image(image: np.ndarray, path: Path):
    """Save an image to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), image)


def _clear_user_sample_folders(user_dir: Path) -> None:
    """Remove every per-character subfolder under ``user_dir``.

    Used when ``/api/samples/upload`` is called with ``replace_existing``
    so a stale glyph from a previous recording cannot leak into the next
    training run. Files at the root of ``user_dir`` (if any) are left
    untouched.
    """
    if not user_dir.exists():
        return
    for entry in user_dir.iterdir():
        if entry.is_dir():
            shutil.rmtree(entry, ignore_errors=True)


def get_recognizer(username: str) -> Optional[HandwritingRecognizer]:
    """Get or load a recognizer for a user.

    The cache is shared between request threads, so we hold a lock for the
    full check-or-load to ensure two simultaneous predictions for the same
    user do not each pay the cost of loading the model.
    """
    with _recognizers_lock:
        cached = recognizers.get(username)
        if cached is not None:
            return cached

        model_dir = get_user_model_dir(username)
        model_path = model_dir / 'best_model.keras'

        if not model_path.exists():
            return None

        try:
            recognizer = HandwritingRecognizer(
                model_path=str(model_path),
                labels_path=str(model_dir / 'labels.json')
            )
            recognizers[username] = recognizer
            return recognizer
        except Exception as exc:
            print(f"Error loading model for {username}: {exc}")
            return None


# =============================================================================
# API ENDPOINTS - SAMPLES
# =============================================================================

@app.route('/api/samples/upload', methods=['POST'])
def upload_samples():
    """
    Upload handwriting samples for a user.

    Request JSON:
    {
        "username": "JohnDoe",
        "samples": {
            "a": "base64_image_data",
            "b": "base64_image_data",
            ...
        },
        "replace_existing": false   // optional, defaults to false
    }

    When ``replace_existing`` is ``true`` every previously uploaded character
    folder for the user is cleared before the new samples are written. This
    is the safe option when re-recording an entire alphabet because it
    prevents the trainer from picking up a stale glyph that was deleted in
    the new batch.

    OR multipart/form-data with files.
    """
    try:
        # Handle JSON request
        if request.is_json:
            data = request.get_json()
            username = data.get('username')
            samples = data.get('samples', {})
            replace_existing = bool(data.get('replace_existing', False))

            is_valid, error = validate_username(username)
            if not is_valid:
                return jsonify({'error': error}), 400
            username = username.strip()

            user_dir = get_user_raw_dir(username)
            if replace_existing:
                _clear_user_sample_folders(user_dir)
            saved_count = 0
            
            for char_label, image_data in samples.items():
                # Normalize label for filesystem
                safe_label = normalize_label(char_label)
                
                # Decode image
                try:
                    image = decode_base64_image(image_data)
                except Exception as e:
                    print(f"Error decoding image for {char_label}: {e}")
                    continue
                
                # Save image
                char_dir = user_dir / safe_label
                image_path = char_dir / f"{safe_label}.png"
                save_image(image, image_path)
                saved_count += 1
            
            return jsonify({
                'success': True,
                'message': f'Saved {saved_count} samples for user {username}',
                'username': username,
                'samples_saved': saved_count
            })
        
        # Handle multipart form data
        else:
            username = request.form.get('username')
            is_valid, error = validate_username(username)
            if not is_valid:
                return jsonify({'error': error}), 400
            username = username.strip()

            user_dir = get_user_raw_dir(username)
            saved_count = 0
            
            for char_label, file in request.files.items():
                safe_label = normalize_label(char_label)
                
                # Read and decode image
                file_bytes = file.read()
                nparr = np.frombuffer(file_bytes, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
                
                if image is not None:
                    char_dir = user_dir / safe_label
                    image_path = char_dir / f"{safe_label}.png"
                    save_image(image, image_path)
                    saved_count += 1
            
            return jsonify({
                'success': True,
                'message': f'Saved {saved_count} samples for user {username}',
                'username': username,
                'samples_saved': saved_count
            })
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/samples/<username>', methods=['GET'])
def get_user_samples(username: str):
    """Get list of samples for a user."""
    try:
        is_valid, error = validate_username(username)
        if not is_valid:
            return jsonify({'error': error}), 400
        username = username.strip()

        user_dir = get_user_raw_dir(username)
        
        if not user_dir.exists():
            return jsonify({'error': f'User {username} not found'}), 404
        
        samples = {}
        for char_dir in user_dir.iterdir():
            if char_dir.is_dir():
                images = list(char_dir.glob('*.png'))
                samples[char_dir.name] = len(images)
        
        return jsonify({
            'username': username,
            'total_characters': len(samples),
            'samples': samples
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# =============================================================================
# API ENDPOINTS - TRAINING
# =============================================================================

def _make_training_progress_callback(username: str, total_epochs: int):
    """Build a Keras callback that streams per-epoch progress into the
    shared ``training_status`` table.

    Importing TensorFlow at module load time would slow startup of the
    server's non-training endpoints, so the callback class is defined
    lazily here.
    """
    import tensorflow as tf  # local import keeps cold-start cheap

    class _TrainingProgressCallback(tf.keras.callbacks.Callback):
        def on_epoch_end(self, epoch, logs=None):
            logs = logs or {}
            # Dataset generation already pushed progress to 30. Reserve 5%
            # at the tail for the post-training evaluation/save steps.
            completed = epoch + 1
            denominator = max(total_epochs, 1)
            progress = 30 + int(65 * min(completed, denominator) / denominator)
            _update_training_status(username, {
                'status': 'training',
                'progress': progress,
                'message': (
                    f'Epoch {completed}/{total_epochs} \u2014 '
                    f'val_acc={logs.get("val_accuracy", 0.0):.4f} '
                    f'val_loss={logs.get("val_loss", 0.0):.4f}'
                ),
                'epoch': completed,
                'total_epochs': total_epochs,
                'metrics': {
                    key: float(value)
                    for key, value in logs.items()
                },
            })

    return _TrainingProgressCallback()


def run_training_pipeline(username: str, samples_per_char: int = 200, epochs: int = 50):
    """Background training pipeline."""
    try:
        _set_training_status(username, {
            'status': 'generating_dataset',
            'progress': 0,
            'message': 'Generating augmented dataset...',
            'started_at': datetime.now().isoformat()
        })

        # Step 1: Generate dataset
        source_dir = get_user_raw_dir(username)
        output_dir = get_user_dataset_dir(username)

        generator = DatasetGenerator(
            source_dir=str(source_dir),
            output_dir=str(output_dir),
            samples_per_char=samples_per_char,
            target_size=(64, 64),
            grayscale=True
        )

        stats = generator.generate(show_progress=False)

        _update_training_status(username, {
            'status': 'training',
            'progress': 30,
            'message': f'Training model on {stats["total_samples"]} samples...',
            'dataset_stats': {
                'total_samples': stats['total_samples'],
                'num_classes': stats['num_classes']
            }
        })

        # Step 2: Train model
        model_dir = get_user_model_dir(username)

        # Per-epoch progress reporter. The dataset-generation step occupies
        # the first 30% of the progress bar; the remaining 70% is split
        # evenly across the configured epochs.
        progress_callback = _make_training_progress_callback(
            username=username,
            total_epochs=epochs,
        )

        results = train_model(
            dataset_dir=str(output_dir),
            output_dir=str(model_dir),
            model_name='handwriting',
            epochs=epochs,
            batch_size=32,
            learning_rate=1e-3,
            extra_callbacks=[progress_callback],
        )

        # Drop any previously cached recognizer; the next prediction will
        # re-load the freshly trained weights.
        _invalidate_recognizer(username)

        _update_training_status(username, {
            'status': 'completed',
            'progress': 100,
            'message': 'Training completed successfully!',
            'completed_at': datetime.now().isoformat(),
            'results': {
                'test_accuracy': results['test_metrics']['accuracy'],
                'top3_accuracy': results['test_metrics']['top3_accuracy'],
                'model_path': results['model_path']
            }
        })

    except Exception as exc:
        traceback.print_exc()
        _set_training_status(username, {
            'status': 'error',
            'progress': 0,
            'message': f'Training failed: {str(exc)}',
            'error': str(exc)
        })


@app.route('/api/train', methods=['POST'])
def start_training():
    """
    Start training for a user.
    
    Request JSON:
    {
        "username": "JohnDoe",
        "samples_per_char": 200,  // optional
        "epochs": 50              // optional
    }
    """
    try:
        data = request.get_json()
        username = data.get('username')
        samples_per_char = data.get('samples_per_char', 200)
        epochs = data.get('epochs', 50)

        is_valid, error = validate_username(username)
        if not is_valid:
            return jsonify({'error': error}), 400
        username = username.strip()

        # Check if user has samples
        user_dir = get_user_raw_dir(username)
        if not user_dir.exists():
            return jsonify({'error': f'No samples found for user {username}'}), 404
        
        # Check if already training
        existing = _get_training_status(username)
        if existing is not None:
            status = existing.get('status')
            if status in ['generating_dataset', 'training']:
                return jsonify({
                    'error': f'Training already in progress for {username}',
                    'status': existing
                }), 409
        
        # Start training in background
        thread = threading.Thread(
            target=run_training_pipeline,
            args=(username, samples_per_char, epochs)
        )
        thread.start()
        
        return jsonify({
            'success': True,
            'message': f'Training started for {username}',
            'username': username
        })
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/train/status/<username>', methods=['GET'])
def get_training_status(username: str):
    """Get training status for a user."""
    is_valid, error = validate_username(username)
    if not is_valid:
        return jsonify({'error': error}), 400
    username = username.strip()

    snapshot = _get_training_status(username)
    if snapshot is None:
        # Check if model exists
        model_path = get_user_model_dir(username) / 'best_model.keras'
        if model_path.exists():
            return jsonify({
                'username': username,
                'status': 'ready',
                'message': 'Model is trained and ready',
                'model_exists': True
            })
        return jsonify({
            'username': username,
            'status': 'not_started',
            'message': 'Training has not been started',
            'model_exists': False
        })

    return jsonify({
        'username': username,
        **snapshot
    })


# =============================================================================
# API ENDPOINTS - PREDICTION
# =============================================================================

@app.route('/api/predict', methods=['POST'])
def predict_character():
    """
    Predict a single character from an image.
    
    Request JSON:
    {
        "username": "JohnDoe",
        "image": "base64_image_data"
    }
    
    OR multipart/form-data with 'image' file.
    """
    try:
        # Get username and image
        if request.is_json:
            data = request.get_json()
            username = data.get('username')
            image_data = data.get('image')

            if not image_data:
                return jsonify({'error': 'Image is required'}), 400

            try:
                image = decode_base64_image(image_data)
            except ValueError as exc:
                return jsonify({'error': str(exc)}), 400
        else:
            username = request.form.get('username')
            file = request.files.get('image')

            if not file:
                return jsonify({'error': 'Image file is required'}), 400

            file_bytes = file.read()
            nparr = np.frombuffer(file_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
            if image is None:
                return jsonify({'error': 'Could not decode uploaded image'}), 400

        is_valid, error = validate_username(username)
        if not is_valid:
            return jsonify({'error': error}), 400
        username = username.strip()

        # Get recognizer
        recognizer = get_recognizer(username)
        if recognizer is None:
            return jsonify({
                'error': f'No trained model found for {username}. Please train first.'
            }), 404
        
        # Predict
        results = recognizer.predict_with_confidence(image, top_k=5)
        
        return jsonify({
            'success': True,
            'prediction': results[0][0],
            'confidence': results[0][1],
            'top_5': [{'label': label, 'confidence': conf} for label, conf in results]
        })
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/predict/text', methods=['POST'])
def predict_text():
    """
    Predict text from an image containing multiple characters.
    
    Request JSON:
    {
        "username": "JohnDoe",
        "image": "base64_image_data"
    }
    """
    try:
        # Get username and image
        if request.is_json:
            data = request.get_json()
            username = data.get('username')
            image_data = data.get('image')

            if not image_data:
                return jsonify({'error': 'Image is required'}), 400

            try:
                image = decode_base64_image(image_data)
            except ValueError as exc:
                return jsonify({'error': str(exc)}), 400
        else:
            username = request.form.get('username')
            file = request.files.get('image')

            if not file:
                return jsonify({'error': 'Image file is required'}), 400

            file_bytes = file.read()
            nparr = np.frombuffer(file_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
            if image is None:
                return jsonify({'error': 'Could not decode uploaded image'}), 400

        is_valid, error = validate_username(username)
        if not is_valid:
            return jsonify({'error': error}), 400
        username = username.strip()

        # Get recognizer
        recognizer = get_recognizer(username)
        if recognizer is None:
            return jsonify({
                'error': f'No trained model found for {username}. Please train first.'
            }), 404
        
        # Segment characters
        characters = segment_characters(image)
        
        if not characters:
            return jsonify({
                'success': True,
                'text': '',
                'characters_found': 0
            })
        
        # Predict each character
        char_images = [char_img for char_img, _ in characters]
        predictions = recognizer.predict_batch(char_images)
        
        # Build result with positions
        char_results = []
        for (char_img, bbox), pred in zip(characters, predictions):
            x, y, w, h = bbox
            char_results.append({
                'character': pred,
                'x': x,
                'y': y,
                'width': w,
                'height': h
            })
        
        text = ''.join(predictions)
        
        return jsonify({
            'success': True,
            'text': text,
            'characters_found': len(predictions),
            'characters': char_results
        })
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


# =============================================================================
# API ENDPOINTS - USERS & MODELS
# =============================================================================

@app.route('/api/users', methods=['GET'])
def list_users():
    """List all user profiles with samples."""
    try:
        users = []
        
        if RAW_DATA_DIR.exists():
            for user_dir in RAW_DATA_DIR.iterdir():
                if user_dir.is_dir():
                    # Count samples
                    sample_count = sum(
                        1 for char_dir in user_dir.iterdir()
                        if char_dir.is_dir()
                    )
                    
                    # Check if model exists
                    model_exists = (get_user_model_dir(user_dir.name) / 'best_model.keras').exists()
                    
                    users.append({
                        'username': user_dir.name,
                        'sample_count': sample_count,
                        'model_exists': model_exists
                    })
        
        return jsonify({
            'users': users,
            'total': len(users)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/models', methods=['GET'])
def list_models():
    """List all trained models."""
    try:
        models = []
        
        if MODELS_DIR.exists():
            for model_dir in MODELS_DIR.iterdir():
                if model_dir.is_dir():
                    model_path = model_dir / 'best_model.keras'
                    if model_path.exists():
                        # Load config if exists
                        config_path = model_dir / 'training_config.json'
                        config = {}
                        if config_path.exists():
                            with open(config_path, 'r') as f:
                                config = json.load(f)
                        
                        models.append({
                            'name': model_dir.name,
                            'path': str(model_path),
                            'trained_at': config.get('trained_at'),
                            'test_accuracy': config.get('test_metrics', {}).get('accuracy')
                        })
        
        return jsonify({
            'models': models,
            'total': len(models)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# =============================================================================
# API ENDPOINTS - TEXT TO HANDWRITING
# =============================================================================

@app.route('/api/generate', methods=['POST'])
def generate_handwriting():
    """
    Generate handwritten image from text.
    
    Request JSON:
    {
        "username": "JohnDoe",
        "text": "Hello World",
        "char_height": 64,      // optional
        "line_spacing": 1.5,    // optional
        "variation": 0.1        // optional
    }
    """
    try:
        data = request.get_json()
        username = data.get('username')
        text = data.get('text', '')

        is_valid, error = validate_username(username)
        if not is_valid:
            return jsonify({'error': error}), 400
        username = username.strip()

        if not text:
            return jsonify({'error': 'Text is required'}), 400
        
        # Optional parameters
        char_height = data.get('char_height', 64)
        line_spacing = data.get('line_spacing', 1.5)
        variation = data.get('variation', 0.1)
        
        # Generate handwriting
        try:
            generator = HandwritingGenerator(
                username=username,
                char_height=char_height,
                line_spacing=line_spacing,
                variation=variation
            )
            image = generator.generate(text)
        except FileNotFoundError:
            return jsonify({
                'error': f'No samples found for user {username}'
            }), 404
        
        # Convert to base64
        _, buffer = cv2.imencode('.png', image)
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({
            'success': True,
            'image': image_base64,
            'width': image.shape[1],
            'height': image.shape[0],
            'available_chars': generator.available_characters
        })
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate/available/<username>', methods=['GET'])
def get_available_characters(username: str):
    """Get available characters for a user's handwriting."""
    try:
        is_valid, error = validate_username(username)
        if not is_valid:
            return jsonify({'error': error}), 400
        username = username.strip()

        generator = HandwritingGenerator(username=username)
        
        return jsonify({
            'username': username,
            'available_characters': generator.available_characters,
            'count': len(generator.available_characters)
        })
    
    except FileNotFoundError:
        return jsonify({'error': f'No samples found for user {username}'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# =============================================================================
# HEALTH CHECK
# =============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'Handwriting Recognition API',
        'version': '2.1.0',
        'timestamp': datetime.now().isoformat()
    })


# =============================================================================
# MAIN
# =============================================================================

def run_server(host: str = '127.0.0.1', port: int = 5000, debug: bool = False):
    """Run the Flask server."""
    print("=" * 60)
    print("HANDWRITING RECOGNITION API SERVER v2.1")
    print("=" * 60)
    print(f"\nServer starting on http://{host}:{port}")
    print(f"Data directory: {RAW_DATA_DIR}")
    print(f"Models directory: {MODELS_DIR}")
    print("\nEndpoints:")
    print("  POST /api/samples/upload  - Upload handwriting samples")
    print("  POST /api/train           - Start training")
    print("  GET  /api/train/status    - Get training status")
    print("  POST /api/predict         - Predict single character")
    print("  POST /api/predict/text    - Predict text from image")
    print("  POST /api/generate        - Generate handwriting from text")
    print("  GET  /api/users           - List users")
    print("  GET  /api/models          - List models")
    print("  GET  /api/health          - Health check")
    print()
    
    app.run(host=host, port=port, debug=debug, threaded=True)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Run the Handwriting Recognition API server')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', '-p', type=int, default=5000, help='Port to listen on')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    run_server(host=args.host, port=args.port, debug=args.debug)
