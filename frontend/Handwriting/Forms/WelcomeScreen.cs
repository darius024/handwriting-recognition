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
    public partial class WelcomeScreen : Form
    {
        public WelcomeScreen()
        {
            InitializeComponent();
            this.FormBorderStyle = FormBorderStyle.Fixed3D;
            this.Width = Screen.PrimaryScreen.Bounds.Width;
            this.Height = Screen.PrimaryScreen.Bounds.Height;

            labelSchool.Left = (this.ClientSize.Width - labelSchool.Width) / 2;
            labelTitle.Left = (this.ClientSize.Width - labelTitle.Width) / 2;
            buttonStart.Left = (this.ClientSize.Width - buttonStart.Width) / 2;
        }

        private void buttonStart_Click(object sender, EventArgs e)
        {
            this.Hide();
            MainMenu form = new MainMenu();
            form.Show();
        }
    }
}
