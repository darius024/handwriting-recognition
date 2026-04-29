using System;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using Handwriting.Config;
using Handwriting.Models;
using Handwriting.Services;

namespace Handwriting
{
    /// <summary>
    /// Form for recognizing text from uploaded handwriting images.
    /// Users select a trained profile and upload an image for recognition.
    /// </summary>
    public partial class TextRecognition : Form
    {
        #region Private Fields

        private readonly string _samplesDirectory;
        private Bitmap _uploadedImage;

        #endregion

        #region Constructor

        public TextRecognition()
        {
            InitializeComponent();
            FormBorderStyle = FormBorderStyle.Fixed3D;
            Width = Screen.PrimaryScreen.Bounds.Width;
            Height = Screen.PrimaryScreen.Bounds.Height;

            _samplesDirectory = Path.Combine(Application.StartupPath, "Samples");
        }

        #endregion

        #region Form Events

        private void TextRecognition_Load(object sender, EventArgs e)
        {
            LoadProfiles();
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            _uploadedImage?.Dispose();
            base.OnFormClosing(e);
        }

        #endregion

        #region Profile Loading

        private async void LoadProfiles()
        {
            comboBoxProfile.Items.Clear();

            // Try to load from backend API first
            try
            {
                var users = await ApiService.Instance.GetUsersAsync();

                foreach (var user in users)
                {
                    // Add username (not the display name) for API calls
                    if (!comboBoxProfile.Items.Contains(user.Username))
                    {
                        comboBoxProfile.Items.Add(user.Username);
                    }
                }

                if (users.Count > 0)
                {
                    UpdateStatus("Connected to ML Backend", Color.Green);
                }
            }
            catch
            {
                UpdateStatus("ML Backend offline - using local profiles", Color.Orange);
            }

            // Also load local profiles
            if (Directory.Exists(_samplesDirectory))
            {
                var profileDirectories = Directory.GetDirectories(
                    _samplesDirectory, 
                    "*", 
                    SearchOption.TopDirectoryOnly);

                foreach (string dir in profileDirectories)
                {
                    string profileName = Path.GetFileName(dir);
                    if (!comboBoxProfile.Items.Contains(profileName))
                    {
                        comboBoxProfile.Items.Add(profileName);
                    }
                }
            }

            // Select current user if logged in, otherwise first item
            if (comboBoxProfile.Items.Count > 0)
            {
                if (UserSession.IsLoggedIn)
                {
                    // Try to find and select the current user
                    int userIndex = -1;
                    for (int i = 0; i < comboBoxProfile.Items.Count; i++)
                    {
                        if (comboBoxProfile.Items[i].ToString() == UserSession.CurrentUsername)
                        {
                            userIndex = i;
                            break;
                        }
                    }
                    comboBoxProfile.SelectedIndex = userIndex >= 0 ? userIndex : 0;
                }
                else
                {
                    comboBoxProfile.SelectedIndex = 0;
                }
            }
        }

        #endregion

        #region Button Handlers

        private void buttonUpload_Click(object sender, EventArgs e)
        {
            using (var openFileDialog = new OpenFileDialog())
            {
                openFileDialog.CheckFileExists = true;
                openFileDialog.AddExtension = true;
                openFileDialog.Multiselect = false;
                openFileDialog.Filter = 
                    "Image files (*.png;*.jpeg;*.jpg;*.bmp)|*.png;*.jpeg;*.jpg;*.bmp|" +
                    "All files (*.*)|*.*";

                if (openFileDialog.ShowDialog() == DialogResult.OK)
                {
                    textBoxFilePath.Text = openFileDialog.FileName;

                    // Dispose previous image
                    _uploadedImage?.Dispose();

                    // ``new Bitmap(path)`` keeps the file locked for the
                    // lifetime of the bitmap. Read into memory and clone so
                    // the user can move/delete the original file freely.
                    using (var loaded = new Bitmap(openFileDialog.FileName))
                    {
                        _uploadedImage = new Bitmap(loaded);
                    }
                    pictureBoxInput.Image = _uploadedImage;

                    UpdateStatus("Image loaded. Select profile and click Convert.", Color.Blue);
                }
            }
        }

        private async void buttonConvert_Click(object sender, EventArgs e)
        {
            // Validate inputs
            if (_uploadedImage == null)
            {
                MessageBox.Show(
                    "Please upload an image first.",
                    "No Image",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            if (comboBoxProfile.SelectedItem == null)
            {
                MessageBox.Show(
                    "Please select a profile.",
                    "No Profile",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            string username = comboBoxProfile.SelectedItem.ToString();

            // Disable button during processing
            buttonConvert.Enabled = false;
            UpdateStatus("Recognizing text...", Color.Blue);
            textBoxOutput.Text = "Processing...";

            try
            {
                // Try text recognition (multiple characters)
                var result = await ApiService.Instance.PredictTextAsync(username, _uploadedImage);

                if (result.Success)
                {
                    if (string.IsNullOrEmpty(result.Text))
                    {
                        textBoxOutput.Text = "(No characters detected in image)";
                        UpdateStatus("No characters found", Color.Orange);
                    }
                    else
                    {
                        textBoxOutput.Text = result.Text;
                        UpdateStatus($"Recognized {result.CharactersFound} characters", Color.Green);
                    }
                }
                else
                {
                    // Try single character prediction as fallback
                    var singleResult = await ApiService.Instance.PredictCharacterAsync(
                        username, 
                        _uploadedImage);

                    if (singleResult.Success)
                    {
                        textBoxOutput.Text = singleResult.Prediction;
                        UpdateStatus(
                            $"Single character: {singleResult.Prediction} ({singleResult.Confidence:P0})", 
                            Color.Green);
                    }
                    else
                    {
                        textBoxOutput.Text = $"Error: {result.Error}";
                        UpdateStatus("Recognition failed", Color.Red);

                        MessageBox.Show(
                            $"Text recognition failed:\n\n{result.Error}\n\n" +
                            "Make sure:\n" +
                            "1. The Python backend server is running\n" +
                            "2. You have trained a model for this profile",
                            "Recognition Error",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Error);
                    }
                }
            }
            catch (Exception ex)
            {
                textBoxOutput.Text = $"Error: {ex.Message}";
                UpdateStatus("Connection error", Color.Red);

                MessageBox.Show(
                    $"Connection error:\n\n{ex.Message}\n\n" +
                    "Make sure the Python backend server is running:\n" +
                    "  cd backend && python run_server.py",
                    "Connection Error",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
            }
            finally
            {
                buttonConvert.Enabled = true;
            }
        }

        private async void comboBoxProfile_SelectedIndexChanged(object sender, EventArgs e)
        {
            if (comboBoxProfile.SelectedItem == null) return;

            string selectedProfile = comboBoxProfile.SelectedItem.ToString();

            // Check if model exists for this profile
            var status = await ApiService.Instance.GetTrainingStatusAsync(selectedProfile);

            if (status.ModelExists || status.IsCompleted)
            {
                UpdateStatus($"Model ready for '{selectedProfile}'", Color.Green);
                buttonConvert.Enabled = true;
            }
            else if (status.IsTraining)
            {
                UpdateStatus($"Model is currently training for '{selectedProfile}'", Color.Blue);
                buttonConvert.Enabled = false;
            }
            else
            {
                UpdateStatus(
                    $"No trained model for '{selectedProfile}'. Train first in Character Input.", 
                    Color.Orange);
                buttonConvert.Enabled = true; // Still allow trying
            }
        }

        private void buttonRefreshProfiles_Click(object sender, EventArgs e)
        {
            LoadProfiles();
        }

        private void buttonGoBack_Click(object sender, EventArgs e)
        {
            Close();
            new MainMenu().Show();
        }

        #endregion

        #region Helper Methods

        private void UpdateStatus(string message, Color color)
        {
            if (labelStatus != null)
            {
                labelStatus.Text = message;
                labelStatus.ForeColor = color;
            }
        }

        #endregion
    }
}
