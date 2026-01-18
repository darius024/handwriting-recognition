using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Data;
using System.Drawing;
using System.Drawing.Imaging;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace Handwriting
{
    public partial class CharacterInput : Form
    {
        Graphics graphics;
        Bitmap bmap;
        Pen pen;
        List<Bitmap> bitmapList = new List<Bitmap>();
        List<Graphics> graphicsList = new List<Graphics>();
        List<PictureBox> pictureBoxList = new List<PictureBox>();

        bool isDrawing = false;
        bool isErasing = false;
        int cursorX = -1;
        int cursorY = -1;
        int characterCount = 0;
        int currentCharacter = 0;
        int pictureWidth;
        int pictureHeight;

        public CharacterInput()
        {
            InitializeComponent();
            this.FormBorderStyle = FormBorderStyle.Fixed3D;
            pictureWidth = letterA.Width;
            pictureHeight = letterA.Height;

            pen = new Pen(Color.Black, 3);
            pen.StartCap = pen.EndCap = System.Drawing.Drawing2D.LineCap.Round;
        }

        private void CharacterInput_Load(object sender, EventArgs e)
        {
            Control[] matches;
            
            // Find lowercase letter picture boxes (a-z)
            for (char c = 'a'; c <= 'z'; c++)
            {
                matches = this.Controls.Find("letter_" + c, true);
                if (matches.Length > 0 && matches[0] is PictureBox)
                {
                    pictureBoxList.Add((PictureBox)matches[0]);
                }
            }
            
            // Find uppercase letter picture boxes (A-Z)
            for (char c = 'A'; c <= 'Z'; c++)
            {
                matches = this.Controls.Find("letter" + c, true);
                if (matches.Length > 0 && matches[0] is PictureBox)
                {
                    pictureBoxList.Add((PictureBox)matches[0]);
                }
            }
            
            // Find digit picture boxes (0-9)
            for (int i = 0; i <= 9; i++)
            {
                matches = this.Controls.Find("number_" + i, true);
                if (matches.Length > 0 && matches[0] is PictureBox)
                {
                    pictureBoxList.Add((PictureBox)matches[0]);
                }
            }
            
            // Add special character picture boxes
            pictureBoxList.Add(char_ExclamationMark);
            pictureBoxList.Add(char_QuotationMark);
            pictureBoxList.Add(char_Hashtag);
            pictureBoxList.Add(char_Dollar);
            pictureBoxList.Add(char_Ampersat);
            pictureBoxList.Add(char_PercentSign);
            pictureBoxList.Add(char_Asterisk);
            pictureBoxList.Add(char_Slash);
            pictureBoxList.Add(char_PlusSign);
            pictureBoxList.Add(char_Dash);
            pictureBoxList.Add(char_Period);
            pictureBoxList.Add(char_Colon);
            pictureBoxList.Add(char_Semicolon);
            pictureBoxList.Add(char_QuestionMark);
            pictureBoxList.Add(char_LessThan);
            pictureBoxList.Add(char_GreaterThan);
            pictureBoxList.Add(char_EqualSign);
            pictureBoxList.Add(char_Circumflex);
            pictureBoxList.Add(char_OpenParenthesis);
            pictureBoxList.Add(char_CloseParenthesis);
            pictureBoxList.Add(char_OpenBracket);
            pictureBoxList.Add(char_CloseBracket);
            pictureBoxList.Add(char_OpenBrace);
            pictureBoxList.Add(char_CloseBrace);

            // Initialize bitmaps for each picture box
            foreach (PictureBox pictureBox in pictureBoxList)
            {
                bitmapList.Add(new Bitmap(pictureWidth, pictureHeight));
                pictureBox.Image = bitmapList[characterCount];
                graphicsList.Add(Graphics.FromImage(bitmapList[characterCount]));
                graphicsList[characterCount].Clear(Color.White);
                graphicsList[characterCount].SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
                characterCount++;
            }
        }

        private void buttonSave_Click(object sender, EventArgs e)
        {
            string samplesDirectory = Application.StartupPath + "\\Samples";
            System.IO.Directory.CreateDirectory(samplesDirectory + "\\" + textBoxProfileName.Text);
            string profilePath = samplesDirectory + "\\" + textBoxProfileName.Text;

            characterCount = 0;
            
            // Save lowercase letters
            for (char c = 'a'; c <= 'z'; c++)
            {
                bitmapList[characterCount].Save(profilePath + "\\" + c + ".png", ImageFormat.Png);
                characterCount++;
            }
            
            // Save uppercase letters (with underscore suffix to distinguish from lowercase)
            for (char c = 'A'; c <= 'Z'; c++)
            {
                bitmapList[characterCount].Save(profilePath + "\\" + c + "_upper.png", ImageFormat.Png);
                characterCount++;
            }
            
            // Save digits
            for (int i = 0; i <= 9; i++)
            {
                bitmapList[characterCount].Save(profilePath + "\\" + i + ".png", ImageFormat.Png);
                characterCount++;
            }

            // Save special characters
            bitmapList[characterCount].Save(profilePath + "\\" + "exclamation.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "quotation.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "hashtag.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "dollar.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "at.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "percent.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "asterisk.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "slash.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "plus.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "dash.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "period.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "colon.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "semicolon.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "question.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "less_than.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "greater_than.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "equals.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "caret.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "open_paren.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "close_paren.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "open_bracket.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "close_bracket.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "open_brace.png", ImageFormat.Png); characterCount++;
            bitmapList[characterCount].Save(profilePath + "\\" + "close_brace.png", ImageFormat.Png);
            
            MessageBox.Show("Handwriting samples saved successfully!", "Save Complete", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }

        private void PictureBox_MouseMove(object sender, MouseEventArgs e)
        {
            if (isDrawing)
            {
                using (graphics = Graphics.FromImage(bitmapList[currentCharacter]))
                {
                    graphics.DrawLine(pen, new Point(cursorX, cursorY), new Point(e.X, e.Y));
                    cursorX = e.X;
                    cursorY = e.Y;
                }
                pictureBoxList[currentCharacter].Refresh();
            }
        }

        private void PictureBox_MouseDown(object sender, MouseEventArgs e)
        {
            if (isErasing)
            {
                graphicsList[currentCharacter].Clear(Color.White);
                pictureBoxList[currentCharacter].Refresh();
            }
            else
            {
                isDrawing = true;
            }
            cursorX = e.X;
            cursorY = e.Y;
        }

        private void PictureBox_MouseUp(object sender, MouseEventArgs e)
        {
            isDrawing = false;
        }

        private void PictureBox_MouseEnter(object sender, EventArgs e)
        {
            currentCharacter = pictureBoxList.IndexOf(sender as PictureBox);
        }

        private void buttonErase_Click(object sender, EventArgs e)
        {
            isErasing = !isErasing;
            if (labelEraseStatus.Text == "Erase Off")
            {
                labelEraseStatus.Text = "Erase On";
                labelEraseStatus.ForeColor = Color.Green;
            }
            else
            {
                labelEraseStatus.Text = "Erase Off";
                labelEraseStatus.ForeColor = Color.Firebrick;
            }
        }

        private void buttonGoBack_Click(object sender, EventArgs e)
        {
            this.Hide();
            MainMenu form = new MainMenu();
            form.Show();
        }
    }
}
