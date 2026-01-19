using System;
using System.Drawing;
using System.Linq;
using System.Windows.Forms;
using Handwriting.Models;
using Handwriting.Services;

namespace Handwriting
{
    /// <summary>
    /// Login form for selecting or creating a user profile.
    /// </summary>
    public partial class Login : Form
    {
        #region Constructor

        public Login()
        {
            InitializeComponent();
        }

        #endregion

        #region Form Events

        private async void Login_Load(object sender, EventArgs e)
        {
            await LoadProfilesAsync();
        }

        #endregion

        #region Profile Loading

        private async System.Threading.Tasks.Task LoadProfilesAsync()
        {
            comboBoxProfiles.Items.Clear();
            UpdateStatus("Loading profiles...", Color.Gray);

            try
            {
                // First, load local profiles
                var localProfiles = UserSession.GetLocalProfiles();
                foreach (var profile in localProfiles)
                {
                    comboBoxProfiles.Items.Add(profile);
                }

                // Try to load from backend API
                bool isConnected = await ApiService.Instance.CheckHealthAsync();
                
                if (isConnected)
                {
                    var users = await ApiService.Instance.GetUsersAsync();
                    
                    foreach (var user in users)
                    {
                        // Add if not already in list
                        if (!comboBoxProfiles.Items.Contains(user.Username))
                        {
                            // Add with indicator if model exists
                            string displayName = user.ModelExists 
                                ? $"{user.Username} ✓" 
                                : user.Username;
                            
                            // Store the actual username, not the display name
                            if (!comboBoxProfiles.Items.Cast<string>()
                                .Any(item => item.Replace(" ✓", "") == user.Username))
                            {
                                comboBoxProfiles.Items.Add(user.ModelExists 
                                    ? $"{user.Username} ✓" 
                                    : user.Username);
                            }
                        }
                    }

                    UpdateStatus("Connected to ML Backend. Select or create a profile.", Color.Green);
                }
                else
                {
                    UpdateStatus("Backend offline. Using local profiles only.", Color.Orange);
                }

                // Select first item if available
                if (comboBoxProfiles.Items.Count > 0)
                {
                    comboBoxProfiles.SelectedIndex = 0;
                    buttonLogin.Enabled = true;
                }
                else
                {
                    UpdateStatus("No profiles found. Create a new profile to get started.", Color.Blue);
                }
            }
            catch (Exception ex)
            {
                UpdateStatus($"Error loading profiles: {ex.Message}", Color.Red);
            }
        }

        #endregion

        #region Button Handlers

        private void buttonRefresh_Click(object sender, EventArgs e)
        {
            _ = LoadProfilesAsync();
        }

        private void buttonLogin_Click(object sender, EventArgs e)
        {
            if (comboBoxProfiles.SelectedItem == null)
            {
                MessageBox.Show(
                    "Please select a profile first.",
                    "No Profile Selected",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            // Extract username (remove ✓ indicator if present)
            string selectedItem = comboBoxProfiles.SelectedItem.ToString();
            string username = selectedItem.Replace(" ✓", "").Trim();

            PerformLogin(username);
        }

        private void buttonCreateAndLogin_Click(object sender, EventArgs e)
        {
            string newUsername = textBoxNewProfile.Text.Trim();

            if (string.IsNullOrWhiteSpace(newUsername))
            {
                MessageBox.Show(
                    "Please enter a profile name.",
                    "Empty Name",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            // Validate username (alphanumeric and spaces only)
            if (!IsValidUsername(newUsername))
            {
                MessageBox.Show(
                    "Profile name can only contain letters, numbers, and spaces.",
                    "Invalid Name",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }

            // Check if username already exists
            bool exists = comboBoxProfiles.Items.Cast<string>()
                .Any(item => item.Replace(" ✓", "").Equals(newUsername, StringComparison.OrdinalIgnoreCase));

            if (exists)
            {
                var result = MessageBox.Show(
                    $"Profile '{newUsername}' already exists.\n\nDo you want to log in with this profile?",
                    "Profile Exists",
                    MessageBoxButtons.YesNo,
                    MessageBoxIcon.Question);

                if (result == DialogResult.Yes)
                {
                    PerformLogin(newUsername);
                }
                return;
            }

            // Create new profile and login
            PerformLogin(newUsername);
        }

        #endregion

        #region Event Handlers

        private void textBoxNewProfile_TextChanged(object sender, EventArgs e)
        {
            buttonCreateAndLogin.Enabled = !string.IsNullOrWhiteSpace(textBoxNewProfile.Text);
        }

        #endregion

        #region Helper Methods

        private void PerformLogin(string username)
        {
            if (UserSession.Login(username))
            {
                UpdateStatus($"Logged in as '{username}'", Color.Green);
                
                // Navigate to main menu
                Hide();
                new MainMenu().Show();
            }
            else
            {
                MessageBox.Show(
                    "Failed to log in. Please try again.",
                    "Login Error",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
            }
        }

        private bool IsValidUsername(string username)
        {
            // Allow letters, numbers, spaces, and common name characters
            foreach (char c in username)
            {
                if (!char.IsLetterOrDigit(c) && c != ' ' && c != '-' && c != '_')
                {
                    return false;
                }
            }
            return true;
        }

        private void UpdateStatus(string message, Color color)
        {
            labelStatus.Text = message;
            labelStatus.ForeColor = color;
        }

        #endregion
    }
}
