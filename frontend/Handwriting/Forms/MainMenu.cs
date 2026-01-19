using System;
using System.Drawing;
using System.Windows.Forms;
using Handwriting.Services;

namespace Handwriting
{
    /// <summary>
    /// Main menu form providing navigation to the application's main features.
    /// </summary>
    public partial class MainMenu : Form
    {
        #region Constructor

        public MainMenu()
        {
            InitializeComponent();
            FormBorderStyle = FormBorderStyle.Fixed3D;
            Width = Screen.PrimaryScreen.Bounds.Width;
            Height = Screen.PrimaryScreen.Bounds.Height;

            CenterControls();
            UpdateUserDisplay();
        }

        #endregion

        #region Private Methods

        private void CenterControls()
        {
            labelTitle.Left = (ClientSize.Width - labelTitle.Width) / 2;
            buttonCaptureSamples.Left = (ClientSize.Width - buttonCaptureSamples.Width) / 2;
            buttonRecognizeText.Left = (ClientSize.Width - buttonRecognizeText.Width) / 2;
            buttonTextToHandwriting.Left = (ClientSize.Width - buttonTextToHandwriting.Width) / 2;
        }

        private void UpdateUserDisplay()
        {
            if (UserSession.IsLoggedIn)
            {
                labelCurrentUser.Text = $"Logged in as: {UserSession.CurrentUsername}";
                labelCurrentUser.Visible = true;
                buttonLogout.Visible = true;
            }
            else
            {
                labelCurrentUser.Visible = false;
                buttonLogout.Visible = false;
            }
        }

        #endregion

        #region Button Handlers

        private void buttonCaptureSamples_Click(object sender, EventArgs e)
        {
            Hide();
            new CharacterInput().Show();
        }

        private void buttonRecognizeText_Click(object sender, EventArgs e)
        {
            Hide();
            new TextRecognition().Show();
        }

        private void buttonTextToHandwriting_Click(object sender, EventArgs e)
        {
            Hide();
            new TextToHandwriting().Show();
        }

        private void buttonLogout_Click(object sender, EventArgs e)
        {
            var result = MessageBox.Show(
                "Are you sure you want to logout?",
                "Logout",
                MessageBoxButtons.YesNo,
                MessageBoxIcon.Question);

            if (result == DialogResult.Yes)
            {
                UserSession.Logout();
                Hide();
                new Login().Show();
            }
        }

        #endregion
    }
}
