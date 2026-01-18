using System;
using System.Drawing;
using System.Windows.Forms;

namespace Handwriting
{
    /// <summary>
    /// Welcome screen shown on application startup.
    /// </summary>
    public partial class WelcomeScreen : Form
    {
        #region Constructor

        public WelcomeScreen()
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
            labelSchool.Left = (ClientSize.Width - labelSchool.Width) / 2;
            labelTitle.Left = (ClientSize.Width - labelTitle.Width) / 2;
            buttonStart.Left = (ClientSize.Width - buttonStart.Width) / 2;
        }

        #endregion

        #region Button Handlers

        private void buttonStart_Click(object sender, EventArgs e)
        {
            Hide();
            new MainMenu().Show();
        }

        #endregion
    }
}
