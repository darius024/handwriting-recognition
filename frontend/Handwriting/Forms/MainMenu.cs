using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Data;
using System.Drawing;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace Handwriting
{
    public partial class MainMenu : Form
    {
        public MainMenu()
        {
            InitializeComponent();
            this.FormBorderStyle = FormBorderStyle.Fixed3D;
            this.Width = Screen.PrimaryScreen.Bounds.Width;
            this.Height = Screen.PrimaryScreen.Bounds.Height;

            labelTitle.Left = (this.ClientSize.Width - labelTitle.Width) / 2;
            buttonCaptureSamples.Left = (this.ClientSize.Width - buttonCaptureSamples.Width) / 2;
            buttonRecognizeText.Left = (this.ClientSize.Width - buttonRecognizeText.Width) / 2;
        }

        private void buttonCaptureSamples_Click(object sender, EventArgs e)
        {
            this.Hide();
            CharacterInput form = new CharacterInput();
            form.Show();
        }

        private void buttonRecognizeText_Click(object sender, EventArgs e)
        {
            this.Hide();
            TextRecognition form = new TextRecognition();
            form.Show();
        }
    }
}
