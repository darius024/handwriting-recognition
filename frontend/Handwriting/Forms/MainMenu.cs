using System;
using System.Drawing;
using System.Windows.Forms;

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

        #endregion
    }
}
