using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Threading.Tasks;
using System.Windows.Forms;
using Handwriting.Config;
using Handwriting.Models;
using Handwriting.Services;
using System.Linq;

namespace Handwriting
{
    /// <summary>
    /// Form for capturing handwriting samples for all characters.
    /// Users draw each character which can then be uploaded and used for training.
    /// </summary>
    public partial class CharacterInput : Form
    {
        #region Private Fields

        // Drawing state
        private readonly List<Bitmap> _bitmapList = new List<Bitmap>();
        private readonly List<Graphics> _graphicsList = new List<Graphics>();
        private readonly List<PictureBox> _pictureBoxList = new List<PictureBox>();
        private readonly List<string> _characterLabels = new List<string>();
        private readonly Pen _drawingPen;

        private bool _isDrawing;
        private bool _isErasing;
        private int _cursorX = -1;
        private int _cursorY = -1;
        private int _currentCharacterIndex;
        private readonly int _pictureWidth;
        private readonly int _pictureHeight;

        // Training state
        private bool _isTraining;

        #endregion

        #region Constructor

        public CharacterInput()
        {
            InitializeComponent();
            FormBorderStyle = FormBorderStyle.Fixed3D;
            
            _pictureWidth = letterA.Width;
            _pictureHeight = letterA.Height;

            _drawingPen = new Pen(Color.Black, AppSettings.PenWidth)
            {
                StartCap = LineCap.Round,
                EndCap = LineCap.Round
            };
        }

        #endregion

        #region Form Events

        private async void CharacterInput_Load(object sender, EventArgs e)
        {
            InitializePictureBoxes();
            InitializeBitmaps();
            
            // Pre-fill with current user if logged in
            if (UserSession.IsLoggedIn)
            {
                textBoxProfileName.Text = UserSession.CurrentUsername;
            }
            
            await CheckApiConnectionAsync();
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            // Clean up drawing resources
            _drawingPen?.Dispose();
            
            foreach (var graphics in _graphicsList)
            {
                graphics?.Dispose();
            }
            
            foreach (var bitmap in _bitmapList)
            {
                bitmap?.Dispose();
            }

            base.OnFormClosing(e);
        }

        #endregion

        #region Initialization

        private void InitializePictureBoxes()
        {
            // Find lowercase letter picture boxes (a-z)
            for (char c = 'a'; c <= 'z'; c++)
            {
                AddPictureBoxIfExists($"letter_{c}", c.ToString());
            }
            
            // Find uppercase letter picture boxes (A-Z)
            for (char c = 'A'; c <= 'Z'; c++)
            {
                AddPictureBoxIfExists($"letter{c}", $"{c}_upper");
            }
            
            // Find digit picture boxes (0-9)
            for (int i = 0; i <= 9; i++)
            {
                AddPictureBoxIfExists($"number_{i}", i.ToString());
            }
            
            // Add special character picture boxes
            AddSpecialCharIfExists(char_ExclamationMark, "exclamation");
            AddSpecialCharIfExists(char_QuotationMark, "quote");
            AddSpecialCharIfExists(char_Hashtag, "hashtag");
            AddSpecialCharIfExists(char_Dollar, "dollar");
            AddSpecialCharIfExists(char_Ampersat, "at");
            AddSpecialCharIfExists(char_PercentSign, "percent");
            AddSpecialCharIfExists(char_Asterisk, "asterisk");
            AddSpecialCharIfExists(char_Slash, "slash");
            AddSpecialCharIfExists(char_PlusSign, "plus");
            AddSpecialCharIfExists(char_Dash, "dash");
            AddSpecialCharIfExists(char_Period, "period");
            AddSpecialCharIfExists(char_Colon, "colon");
            AddSpecialCharIfExists(char_Semicolon, "semicolon");
            AddSpecialCharIfExists(char_QuestionMark, "question");
            AddSpecialCharIfExists(char_LessThan, "less");
            AddSpecialCharIfExists(char_GreaterThan, "greater");
            AddSpecialCharIfExists(char_EqualSign, "equals");
            AddSpecialCharIfExists(char_Circumflex, "caret");
            AddSpecialCharIfExists(char_OpenParenthesis, "lparen");
            AddSpecialCharIfExists(char_CloseParenthesis, "rparen");
            AddSpecialCharIfExists(char_OpenBracket, "lbracket");
            AddSpecialCharIfExists(char_CloseBracket, "rbracket");
            AddSpecialCharIfExists(char_OpenBrace, "lbrace");
            AddSpecialCharIfExists(char_CloseBrace, "rbrace");
        }

        private void AddPictureBoxIfExists(string controlName, string label)
        {
            var matches = Controls.Find(controlName, true);
            if (matches.Length > 0 && matches[0] is PictureBox pictureBox)
            {
                _pictureBoxList.Add(pictureBox);
                _characterLabels.Add(label);
            }
        }

        private void AddSpecialCharIfExists(PictureBox pictureBox, string label)
        {
            if (pictureBox != null)
            {
                _pictureBoxList.Add(pictureBox);
                _characterLabels.Add(label);
            }
        }

        private void InitializeBitmaps()
        {
            for (int i = 0; i < _pictureBoxList.Count; i++)
            {
                var bitmap = new Bitmap(_pictureWidth, _pictureHeight);
                _bitmapList.Add(bitmap);
                _pictureBoxList[i].Image = bitmap;

                var graphics = Graphics.FromImage(bitmap);
                graphics.Clear(Color.White);
                graphics.SmoothingMode = SmoothingMode.AntiAlias;
                _graphicsList.Add(graphics);

                // The Designer only wires MouseDown/Up/Move/Enter; we attach
                // MouseLeave here so that releasing the mouse outside a box
                // cannot cause a phantom stroke when the cursor enters the
                // next one.
                _pictureBoxList[i].MouseLeave += PictureBoxes_MouseLeave;
            }
        }

        private async Task CheckApiConnectionAsync()
        {
            bool isConnected = await ApiService.Instance.CheckHealthAsync();
            if (isConnected)
            {
                UpdateStatus("Connected to ML Backend", Color.Green);
            }
            else
            {
                UpdateStatus("ML Backend offline - Start the Python server", Color.Orange);
            }
        }

        #endregion

        #region Drawing Event Handlers

        // The Designer wires every picture box to ``PictureBoxes_Mouse*``.
        // The names below must therefore stay in sync with the Designer or
        // the form will not compile.
        private void PictureBoxes_MouseMove(object sender, MouseEventArgs e)
        {
            if (!_isDrawing) return;

            // The drawing surface is the ``Graphics`` we cached in
            // ``InitializeBitmaps``. Allocating a new ``Graphics`` per move
            // event would leak GDI handles under fast strokes and skip the
            // anti-alias state that was configured once at startup.
            var graphics = _graphicsList[_currentCharacterIndex];
            graphics.DrawLine(_drawingPen, new Point(_cursorX, _cursorY), new Point(e.X, e.Y));
            _cursorX = e.X;
            _cursorY = e.Y;
            _pictureBoxList[_currentCharacterIndex].Refresh();
        }

        private void PictureBoxes_MouseDown(object sender, MouseEventArgs e)
        {
            if (_isErasing)
            {
                _graphicsList[_currentCharacterIndex].Clear(Color.White);
                _pictureBoxList[_currentCharacterIndex].Refresh();
            }
            else
            {
                _isDrawing = true;
            }
            _cursorX = e.X;
            _cursorY = e.Y;
        }

        private void PictureBoxes_MouseUp(object sender, MouseEventArgs e)
        {
            _isDrawing = false;
        }

        private void PictureBoxes_MouseEnter(object sender, EventArgs e)
        {
            _currentCharacterIndex = _pictureBoxList.IndexOf(sender as PictureBox);
        }

        private void PictureBoxes_MouseLeave(object sender, EventArgs e)
        {
            // If the user releases the mouse outside the picture box we
            // would otherwise still be in drawing mode the next time they
            // enter another box, drawing a phantom line from the previous
            // cursor position into the new glyph. Reset on leave to make
            // the gesture self-contained per picture box.
            _isDrawing = false;
        }

        #endregion

        #region Button Handlers

        private void buttonSave_Click(object sender, EventArgs e)
        {
            if (!ValidateProfileName()) return;

            SaveSamplesLocally();
            _ = UploadSamplesToBackendAsync();
        }

        private async void buttonTrain_Click(object sender, EventArgs e)
        {
            if (!ValidateProfileName()) return;

            if (_isTraining)
            {
                MessageBox.Show(
                    "Training is already in progress.", 
                    "Training", 
                    MessageBoxButtons.OK, 
                    MessageBoxIcon.Information);
                return;
            }

            string username = textBoxProfileName.Text.Trim();

            var confirmResult = MessageBox.Show(
                $"Start training model for '{username}'?\n\n" +
                "This will:\n" +
                $"• Generate ~{AppSettings.DefaultSamplesPerChar * _characterLabels.Count:N0} augmented training images\n" +
                $"• Train a CNN model (~5-30 minutes)\n" +
                "• Save the trained model for recognition\n\n" +
                "Make sure you have uploaded your samples first.",
                "Start Training",
                MessageBoxButtons.YesNo,
                MessageBoxIcon.Question);

            if (confirmResult != DialogResult.Yes) return;

            await StartTrainingAsync(username);
        }

        private void buttonErase_Click(object sender, EventArgs e)
        {
            _isErasing = !_isErasing;
            
            labelEraseStatus.Text = _isErasing ? "Erase On" : "Erase Off";
            labelEraseStatus.ForeColor = _isErasing ? Color.Green : Color.Firebrick;
        }

        private void buttonClearAll_Click(object sender, EventArgs e)
        {
            var result = MessageBox.Show(
                "Clear all character drawings?",
                "Clear All",
                MessageBoxButtons.YesNo,
                MessageBoxIcon.Question);

            if (result == DialogResult.Yes)
            {
                for (int i = 0; i < _graphicsList.Count; i++)
                {
                    _graphicsList[i].Clear(Color.White);
                    _pictureBoxList[i].Refresh();
                }
            }
        }

        private void buttonGoBack_Click(object sender, EventArgs e)
        {
            Close();
            new MainMenu().Show();
        }

        #endregion

        #region Helper Methods

        private bool ValidateProfileName()
        {
            if (string.IsNullOrWhiteSpace(textBoxProfileName.Text))
            {
                MessageBox.Show(
                    "Please enter a profile name.",
                    "Profile Name Required",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return false;
            }
            return true;
        }

        private void UpdateStatus(string message, Color color)
        {
            if (labelStatus != null)
            {
                labelStatus.Text = message;
                labelStatus.ForeColor = color;
            }
        }

        private void SaveSamplesLocally()
        {
            string profileName = textBoxProfileName.Text.Trim();
            string samplesDirectory = Path.Combine(Application.StartupPath, "Samples", profileName);
            Directory.CreateDirectory(samplesDirectory);

            for (int i = 0; i < _bitmapList.Count && i < _characterLabels.Count; i++)
            {
                string label = _characterLabels[i];
                string filePath = Path.Combine(samplesDirectory, $"{label}.png");
                _bitmapList[i].Save(filePath, ImageFormat.Png);
            }
        }

        private async Task UploadSamplesToBackendAsync()
        {
            string username = textBoxProfileName.Text.Trim();
            UpdateStatus("Uploading samples to ML Backend...", Color.Blue);

            // Build samples dictionary
            var samples = new Dictionary<string, Bitmap>();
            for (int i = 0; i < _bitmapList.Count && i < _characterLabels.Count; i++)
            {
                samples[_characterLabels[i]] = _bitmapList[i];
            }

            var result = await ApiService.Instance.UploadSamplesAsync(username, samples);

            if (result.Success)
            {
                UpdateStatus($"Samples uploaded! {samples.Count} characters saved.", Color.Green);
                MessageBox.Show(
                    $"Handwriting samples saved successfully!\n\n" +
                    $"Profile: {username}\n" +
                    $"Characters: {samples.Count}\n\n" +
                    "You can now train your model by clicking 'Train Model'.",
                    "Save Complete",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Information);
            }
            else
            {
                UpdateStatus("Upload failed - samples saved locally", Color.Orange);
                MessageBox.Show(
                    $"Samples saved locally but upload to ML Backend failed.\n\n" +
                    $"Error: {result.Error}\n\n" +
                    "Make sure the Python backend server is running:\n" +
                    "  cd backend && python run_server.py",
                    "Upload Failed",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
            }
        }

        private async Task StartTrainingAsync(string username)
        {
            _isTraining = true;
            UpdateStatus("Starting training...", Color.Blue);

            var result = await ApiService.Instance.StartTrainingAsync(username);

            if (result.Success)
            {
                await PollTrainingStatusAsync(username);
            }
            else
            {
                _isTraining = false;
                UpdateStatus("Training failed to start", Color.Red);
                MessageBox.Show(
                    $"Failed to start training:\n\n{result.Message}\n\n" +
                    "Make sure the Python backend server is running.",
                    "Training Error",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
            }
        }

        private async Task PollTrainingStatusAsync(string username)
        {
            while (_isTraining)
            {
                await Task.Delay(AppSettings.TrainingPollInterval);

                var status = await ApiService.Instance.GetTrainingStatusAsync(username);

                UpdateStatus($"{status.Message} ({status.Progress}%)", Color.Blue);

                if (status.IsCompleted)
                {
                    _isTraining = false;
                    UpdateStatus("Training completed!", Color.Green);
                    MessageBox.Show(
                        $"Training completed for '{username}'!\n\n" +
                        "Your handwriting model is now ready.\n" +
                        "Go to 'Transform Text' to test it.",
                        "Training Complete",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Information);
                    break;
                }
                else if (status.HasError)
                {
                    _isTraining = false;
                    UpdateStatus($"Training error: {status.Message}", Color.Red);
                    MessageBox.Show(
                        $"Training failed:\n\n{status.Message}",
                        "Training Error",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Error);
                    break;
                }
            }
        }

        #endregion
    }
}
