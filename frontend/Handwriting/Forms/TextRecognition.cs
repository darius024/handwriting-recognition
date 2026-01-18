using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Data;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;
using static System.Windows.Forms.VisualStyles.VisualStyleElement;

namespace Handwriting
{
    public partial class TextRecognition : Form
    {
        string samplesDirectory = Application.StartupPath + "\\Samples";
        
        public TextRecognition()
        {
            InitializeComponent();
            this.FormBorderStyle = FormBorderStyle.Fixed3D;
            this.Width = Screen.PrimaryScreen.Bounds.Width;
            this.Height = Screen.PrimaryScreen.Bounds.Height;

            // Load available handwriting profiles
            string[] profileDirectories = Directory.GetDirectories(samplesDirectory, "*", SearchOption.TopDirectoryOnly);
            foreach (string dir in profileDirectories)
            {
                string[] pathParts = dir.Split('\\');
                comboBoxProfile.Items.Add(pathParts.Last());
            }
        }

        private void buttonUpload_Click(object sender, EventArgs e)
        {
            OpenFileDialog openFileDialog = new OpenFileDialog();
            openFileDialog.CheckFileExists = true;
            openFileDialog.AddExtension = true;
            openFileDialog.Multiselect = false;
            openFileDialog.Filter = "Image files (*.png;*.jpeg;*.jpg)|*.png;*.jpeg;*.jpg|All files (*.*)|*.*";

            if (openFileDialog.ShowDialog() == DialogResult.OK)
            {
                foreach (string fileName in openFileDialog.FileNames)
                {
                    textBoxFilePath.Text = fileName;
                    pictureBoxInput.Image = new Bitmap(openFileDialog.FileName);
                }
            }
        }

        private void comboBoxProfile_SelectedIndexChanged(object sender, EventArgs e)
        {
            string selectedProfile = comboBoxProfile.SelectedItem.ToString();
        }

        private void buttonGoBack_Click(object sender, EventArgs e)
        {
            this.Hide();
            MainMenu form = new MainMenu();
            form.Show();
        }

        private void buttonConvert_Click(object sender, EventArgs e)
        {
            // TODO: Implement actual ML-based text recognition
            textBoxOutput.Text = "This is an example. (Recognition not yet implemented)";
        }
    }
}
