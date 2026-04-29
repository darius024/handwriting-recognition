using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Windows.Forms;
using Handwriting.Config;
using Handwriting.Models;
using Handwriting.Services;

namespace Handwriting
{
    /// <summary>
    /// Form for generating handwritten images from text input.
    /// Uses the user's handwriting samples to create personalized output.
    /// </summary>
    public partial class TextToHandwriting : Form
    {
        #region Private Fields

        private Bitmap _generatedImage;
        private string _selectedUsername;

        #endregion

        #region Constructor

        public TextToHandwriting()
        {
            InitializeComponent();
        }

        #endregion

        #region Form Events

        private void TextToHandwriting_Load(object sender, EventArgs e)
        {
            LoadProfiles();
            UpdateVariationLabel();
            UpdateGenerateButtonState();
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            _generatedImage?.Dispose();
            base.OnFormClosing(e);
        }

        #endregion

        #region Profile Loading

        private async void LoadProfiles()
        {
            comboBoxProfile.Items.Clear();

            try
            {
                // Check if backend is available
                bool isHealthy = await ApiService.Instance.CheckHealthAsync();
                
                if (!isHealthy)
                {
                    UpdateStatus("Backend offline. Start the Python server first.", Color.Red);
                    buttonGenerate.Enabled = false;
                    return;
                }

                // Load users from backend
                var users = await ApiService.Instance.GetUsersAsync();

                foreach (var user in users)
                {
                    // Only show users with samples (needed for generation)
                    if (user.SampleCount > 0)
                    {
                        comboBoxProfile.Items.Add(user.Username);
                    }
                }

                if (comboBoxProfile.Items.Count > 0)
                {
                    // Select current user if logged in, otherwise first item
                    if (UserSession.IsLoggedIn)
                    {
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
                    UpdateStatus("Connected to ML Backend. Ready to generate!", Color.Green);
                }
                else
                {
                    UpdateStatus("No profiles with samples found. Capture samples first.", Color.Orange);
                    buttonGenerate.Enabled = false;
                }
            }
            catch (Exception ex)
            {
                UpdateStatus($"Connection error: {ex.Message}", Color.Red);
                buttonGenerate.Enabled = false;
            }
        }

        #endregion

        #region Generation

        private async void buttonGenerate_Click(object sender, EventArgs e)
        {
            // Validate inputs
            if (string.IsNullOrEmpty(_selectedUsername))
            {
                MessageBox.Show(
                    "Please select a profile first.",
                    "No Profile Selected",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            string text = textBoxInput.Text;
            if (string.IsNullOrWhiteSpace(text))
            {
                MessageBox.Show(
                    "Please enter some text to convert.",
                    "No Text",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            // Get settings
            int charHeight = (int)numericCharHeight.Value;
            double lineSpacing = (double)numericLineSpacing.Value;
            double variation = trackBarVariation.Value / 100.0;

            // Update UI for loading
            SetLoadingState(true);
            UpdateStatus("Generating handwriting...", Color.Blue);

            try
            {
                // Call API
                var result = await ApiService.Instance.GenerateHandwritingAsync(
                    _selectedUsername,
                    text,
                    charHeight,
                    lineSpacing,
                    variation);

                if (result.Success && !string.IsNullOrEmpty(result.ImageBase64))
                {
                    // Decode base64 image. ``Bitmap`` keeps a reference to the
                    // backing stream for the lifetime of the bitmap, so we
                    // must clone the decoded bitmap before disposing the
                    // stream — otherwise random GDI+ errors appear later
                    // when the bitmap is drawn or saved.
                    byte[] imageBytes = Convert.FromBase64String(result.ImageBase64);
                    Bitmap copy;
                    using (var ms = new MemoryStream(imageBytes))
                    using (var loaded = new Bitmap(ms))
                    {
                        copy = new Bitmap(loaded);
                    }
                    _generatedImage?.Dispose();
                    _generatedImage = copy;
                    pictureBoxOutput.Image = _generatedImage;

                    // Update UI
                    buttonSave.Enabled = true;
                    buttonCopy.Enabled = true;
                    UpdateStatus("Handwriting generated successfully!", Color.Green);
                    labelOutputInfo.Text = $"Size: {result.Width} × {result.Height} px";
                }
                else
                {
                    string errorMsg = result.Error ?? "Unknown error occurred";
                    UpdateStatus($"Generation failed: {errorMsg}", Color.Red);

                    // Show helpful error message
                    if (errorMsg.Contains("No samples found"))
                    {
                        MessageBox.Show(
                            $"No handwriting samples found for '{_selectedUsername}'.\n\n" +
                            "Please go to 'Capture Handwriting Samples' first and " +
                            "create samples for this profile.",
                            "No Samples",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Warning);
                    }
                    else
                    {
                        MessageBox.Show(
                            $"Failed to generate handwriting:\n\n{errorMsg}",
                            "Generation Error",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Error);
                    }
                }
            }
            catch (Exception ex)
            {
                UpdateStatus("Connection error", Color.Red);
                MessageBox.Show(
                    $"Failed to connect to the backend server:\n\n{ex.Message}\n\n" +
                    "Make sure the Python backend is running:\n" +
                    "  cd backend && python run_server.py",
                    "Connection Error",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
            }
            finally
            {
                SetLoadingState(false);
            }
        }

        #endregion

        #region Save & Copy

        private void buttonSave_Click(object sender, EventArgs e)
        {
            if (_generatedImage == null)
            {
                MessageBox.Show(
                    "No image to save. Generate handwriting first.",
                    "No Image",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            using (var saveDialog = new SaveFileDialog())
            {
                saveDialog.Title = "Save Handwriting Image";
                saveDialog.Filter = "PNG Image (*.png)|*.png|JPEG Image (*.jpg)|*.jpg|Bitmap (*.bmp)|*.bmp|All files (*.*)|*.*";
                saveDialog.DefaultExt = "png";
                saveDialog.FileName = $"handwriting_{DateTime.Now:yyyyMMdd_HHmmss}";

                if (saveDialog.ShowDialog() == DialogResult.OK)
                {
                    try
                    {
                        // Determine format based on extension
                        string ext = Path.GetExtension(saveDialog.FileName).ToLower();
                        ImageFormat format = ImageFormat.Png;
                        
                        if (ext == ".jpg" || ext == ".jpeg")
                            format = ImageFormat.Jpeg;
                        else if (ext == ".bmp")
                            format = ImageFormat.Bmp;

                        _generatedImage.Save(saveDialog.FileName, format);
                        
                        UpdateStatus($"Saved to: {Path.GetFileName(saveDialog.FileName)}", Color.Green);
                        
                        MessageBox.Show(
                            $"Image saved successfully!\n\n{saveDialog.FileName}",
                            "Saved",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Information);
                    }
                    catch (Exception ex)
                    {
                        MessageBox.Show(
                            $"Failed to save image:\n\n{ex.Message}",
                            "Save Error",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Error);
                    }
                }
            }
        }

        private void buttonCopy_Click(object sender, EventArgs e)
        {
            if (_generatedImage == null)
            {
                MessageBox.Show(
                    "No image to copy. Generate handwriting first.",
                    "No Image",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            try
            {
                Clipboard.SetImage(_generatedImage);
                UpdateStatus("Image copied to clipboard!", Color.Green);
            }
            catch (Exception ex)
            {
                MessageBox.Show(
                    $"Failed to copy image to clipboard:\n\n{ex.Message}",
                    "Copy Error",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
            }
        }

        #endregion

        #region Event Handlers

        private void comboBoxProfile_SelectedIndexChanged(object sender, EventArgs e)
        {
            if (comboBoxProfile.SelectedItem != null)
            {
                _selectedUsername = comboBoxProfile.SelectedItem.ToString();
                UpdateStatus($"Profile '{_selectedUsername}' selected. Ready to generate!", Color.Green);
            }
            else
            {
                _selectedUsername = null;
            }
            UpdateGenerateButtonState();
        }

        private void buttonRefreshProfiles_Click(object sender, EventArgs e)
        {
            LoadProfiles();
        }

        private void textBoxInput_TextChanged(object sender, EventArgs e)
        {
            UpdateGenerateButtonState();
        }

        private void trackBarVariation_Scroll(object sender, EventArgs e)
        {
            UpdateVariationLabel();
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

        private void UpdateVariationLabel()
        {
            labelVariationValue.Text = $"{trackBarVariation.Value}%";
        }

        private void UpdateGenerateButtonState()
        {
            bool hasProfile = !string.IsNullOrEmpty(_selectedUsername);
            bool hasText = !string.IsNullOrWhiteSpace(textBoxInput.Text);
            buttonGenerate.Enabled = hasProfile && hasText;
        }

        private void SetLoadingState(bool isLoading)
        {
            progressBar.Visible = isLoading;
            buttonGenerate.Enabled = !isLoading;
            textBoxInput.Enabled = !isLoading;
            comboBoxProfile.Enabled = !isLoading;
            panelSettings.Enabled = !isLoading;
            buttonRefreshProfiles.Enabled = !isLoading;

            if (isLoading)
            {
                Cursor = Cursors.WaitCursor;
            }
            else
            {
                Cursor = Cursors.Default;
                UpdateGenerateButtonState();
            }
        }

        #endregion
    }
}
