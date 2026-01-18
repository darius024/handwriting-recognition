"""
Tests for REST API Endpoints

Integration tests for the Flask API server.
"""

import pytest
import json
import base64
import numpy as np
import cv2
from pathlib import Path

# Try to import Flask test client
try:
    from src.api import app
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False

pytestmark = pytest.mark.skipif(not FLASK_AVAILABLE, reason="Flask not available")


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_health_check(self, client):
        """Health endpoint should return OK."""
        response = client.get('/api/health')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'version' in data
        assert 'timestamp' in data
    
    def test_health_check_json_content_type(self, client):
        """Health endpoint should return JSON."""
        response = client.get('/api/health')
        
        assert 'application/json' in response.content_type


class TestUsersEndpoint:
    """Tests for users listing endpoint."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_list_users(self, client):
        """Should list users (may be empty)."""
        response = client.get('/api/users')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'users' in data
        assert 'total' in data
        assert isinstance(data['users'], list)
    
    def test_user_structure(self, client):
        """User objects should have expected structure."""
        response = client.get('/api/users')
        data = json.loads(response.data)
        
        # If there are users, check structure
        for user in data['users']:
            assert 'username' in user
            assert 'sample_count' in user
            assert 'model_exists' in user


class TestModelsEndpoint:
    """Tests for models listing endpoint."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_list_models(self, client):
        """Should list models (may be empty)."""
        response = client.get('/api/models')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'models' in data
        assert 'total' in data


class TestSamplesUpload:
    """Tests for sample upload endpoint."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    @pytest.fixture
    def sample_image_base64(self):
        """Create a base64-encoded test image."""
        img = np.ones((64, 64), dtype=np.uint8) * 255
        cv2.circle(img, (32, 32), 20, 0, -1)
        _, buffer = cv2.imencode('.png', img)
        return base64.b64encode(buffer).decode('utf-8')
    
    def test_upload_requires_username(self, client, sample_image_base64):
        """Upload should require username."""
        response = client.post(
            '/api/samples/upload',
            data=json.dumps({'samples': {'a': sample_image_base64}}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_upload_requires_samples(self, client):
        """Upload should require samples."""
        response = client.post(
            '/api/samples/upload',
            data=json.dumps({'username': 'test_user'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_upload_valid_samples(self, client, sample_image_base64, temp_dir, monkeypatch):
        """Should accept valid sample upload."""
        # Mock the data directory
        from src import config
        monkeypatch.setattr(config, 'RAW_DATA_DIR', temp_dir)
        
        response = client.post(
            '/api/samples/upload',
            data=json.dumps({
                'username': 'test_user',
                'samples': {'a': sample_image_base64, 'b': sample_image_base64}
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data.get('success', False) or 'saved' in str(data).lower()


class TestPredictEndpoint:
    """Tests for prediction endpoint."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    @pytest.fixture
    def sample_image_base64(self):
        """Create a base64-encoded test image."""
        img = np.ones((64, 64), dtype=np.uint8) * 255
        cv2.putText(img, 'A', (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.5, 0, 2)
        _, buffer = cv2.imencode('.png', img)
        return base64.b64encode(buffer).decode('utf-8')
    
    def test_predict_requires_username(self, client, sample_image_base64):
        """Predict should require username."""
        response = client.post(
            '/api/predict',
            data=json.dumps({'image': sample_image_base64}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
    
    def test_predict_requires_image(self, client):
        """Predict should require image."""
        response = client.post(
            '/api/predict',
            data=json.dumps({'username': 'test_user'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
    
    def test_predict_nonexistent_user(self, client, sample_image_base64):
        """Should handle nonexistent user gracefully."""
        response = client.post(
            '/api/predict',
            data=json.dumps({
                'username': 'nonexistent_user_12345',
                'image': sample_image_base64
            }),
            content_type='application/json'
        )
        
        # Should return error, not crash
        assert response.status_code in [400, 404, 500]
        data = json.loads(response.data)
        assert 'error' in data


class TestTrainEndpoint:
    """Tests for training endpoint."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_train_requires_username(self, client):
        """Train should require username."""
        response = client.post(
            '/api/train',
            data=json.dumps({}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
    
    def test_train_nonexistent_user(self, client):
        """Should handle nonexistent user."""
        response = client.post(
            '/api/train',
            data=json.dumps({'username': 'nonexistent_user_xyz'}),
            content_type='application/json'
        )
        
        # Should return error about missing data
        assert response.status_code in [400, 404, 500]


class TestTrainStatusEndpoint:
    """Tests for training status endpoint."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_status_nonexistent_user(self, client):
        """Should return status for nonexistent user."""
        response = client.get('/api/train/status/nonexistent_user_abc')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        # Should indicate no training/no model
        assert 'status' in data or 'model_exists' in data


class TestGenerateEndpoint:
    """Tests for text-to-handwriting generation endpoint."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_generate_requires_username(self, client):
        """Generate should require username."""
        response = client.post(
            '/api/generate',
            data=json.dumps({'text': 'Hello'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
    
    def test_generate_requires_text(self, client):
        """Generate should require text."""
        response = client.post(
            '/api/generate',
            data=json.dumps({'username': 'test_user'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
    
    def test_generate_nonexistent_user(self, client):
        """Should handle nonexistent user."""
        response = client.post(
            '/api/generate',
            data=json.dumps({
                'username': 'nonexistent_user_gen',
                'text': 'Hello'
            }),
            content_type='application/json'
        )
        
        # Should return 404 for missing user
        assert response.status_code in [404, 500]


class TestAPIErrorHandling:
    """Tests for API error handling."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_invalid_json(self, client):
        """Should handle invalid JSON."""
        response = client.post(
            '/api/samples/upload',
            data='not valid json',
            content_type='application/json'
        )
        
        assert response.status_code in [400, 500]
    
    def test_wrong_method(self, client):
        """Should return 405 for wrong HTTP method."""
        response = client.get('/api/samples/upload')
        
        assert response.status_code == 405
    
    def test_not_found(self, client):
        """Should return 404 for unknown endpoint."""
        response = client.get('/api/unknown/endpoint')
        
        assert response.status_code == 404


class TestAPICORS:
    """Tests for CORS headers."""
    
    @pytest.fixture
    def client(self):
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_cors_preflight(self, client):
        """Should handle CORS preflight requests."""
        response = client.options(
            '/api/health',
            headers={
                'Origin': 'http://localhost:3000',
                'Access-Control-Request-Method': 'GET'
            }
        )
        
        # Should not be 404/405
        assert response.status_code in [200, 204]
