namespace Handwriting
{
    partial class MainMenu
    {
        /// <summary>
        /// Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        /// Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        /// <summary>
        /// Required method for Designer support - do not modify
        /// the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            this.buttonRecognizeText = new System.Windows.Forms.Button();
            this.buttonCaptureSamples = new System.Windows.Forms.Button();
            this.labelTitle = new System.Windows.Forms.Label();
            this.buttonTextToHandwriting = new System.Windows.Forms.Button();
            this.labelCurrentUser = new System.Windows.Forms.Label();
            this.buttonLogout = new System.Windows.Forms.Button();
            this.SuspendLayout();
            // 
            // buttonRecognizeText
            // 
            this.buttonRecognizeText.BackColor = System.Drawing.Color.OrangeRed;
            this.buttonRecognizeText.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonRecognizeText.Font = new System.Drawing.Font("Ravie", 24F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonRecognizeText.ForeColor = System.Drawing.Color.LightYellow;
            this.buttonRecognizeText.Location = new System.Drawing.Point(686, 540);
            this.buttonRecognizeText.Name = "buttonRecognizeText";
            this.buttonRecognizeText.Size = new System.Drawing.Size(500, 75);
            this.buttonRecognizeText.TabIndex = 6;
            this.buttonRecognizeText.Text = "Recognize Text";
            this.buttonRecognizeText.UseVisualStyleBackColor = false;
            this.buttonRecognizeText.Click += new System.EventHandler(this.buttonRecognizeText_Click);
            // 
            // buttonCaptureSamples
            // 
            this.buttonCaptureSamples.BackColor = System.Drawing.Color.Orange;
            this.buttonCaptureSamples.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonCaptureSamples.Font = new System.Drawing.Font("Ravie", 24F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonCaptureSamples.ForeColor = System.Drawing.Color.Ivory;
            this.buttonCaptureSamples.Location = new System.Drawing.Point(532, 430);
            this.buttonCaptureSamples.Name = "buttonCaptureSamples";
            this.buttonCaptureSamples.Size = new System.Drawing.Size(800, 75);
            this.buttonCaptureSamples.TabIndex = 5;
            this.buttonCaptureSamples.Text = "Capture Handwriting Samples";
            this.buttonCaptureSamples.UseVisualStyleBackColor = false;
            this.buttonCaptureSamples.Click += new System.EventHandler(this.buttonCaptureSamples_Click);
            // 
            // labelTitle
            // 
            this.labelTitle.AutoSize = true;
            this.labelTitle.Font = new System.Drawing.Font("Lucida Calligraphy", 48F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelTitle.ForeColor = System.Drawing.Color.IndianRed;
            this.labelTitle.Location = new System.Drawing.Point(280, 237);
            this.labelTitle.Margin = new System.Windows.Forms.Padding(4, 0, 4, 0);
            this.labelTitle.Name = "labelTitle";
            this.labelTitle.Size = new System.Drawing.Size(1172, 103);
            this.labelTitle.TabIndex = 4;
            this.labelTitle.Text = "Handwriting Recognition";
            // 
            // buttonTextToHandwriting
            // 
            this.buttonTextToHandwriting.BackColor = System.Drawing.Color.MediumSlateBlue;
            this.buttonTextToHandwriting.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonTextToHandwriting.Font = new System.Drawing.Font("Ravie", 24F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonTextToHandwriting.ForeColor = System.Drawing.Color.White;
            this.buttonTextToHandwriting.Location = new System.Drawing.Point(686, 650);
            this.buttonTextToHandwriting.Name = "buttonTextToHandwriting";
            this.buttonTextToHandwriting.Size = new System.Drawing.Size(500, 75);
            this.buttonTextToHandwriting.TabIndex = 7;
            this.buttonTextToHandwriting.Text = "Text → Handwriting";
            this.buttonTextToHandwriting.UseVisualStyleBackColor = false;
            this.buttonTextToHandwriting.Click += new System.EventHandler(this.buttonTextToHandwriting_Click);
            // 
            // labelCurrentUser
            // 
            this.labelCurrentUser.AutoSize = true;
            this.labelCurrentUser.BackColor = System.Drawing.Color.Transparent;
            this.labelCurrentUser.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelCurrentUser.ForeColor = System.Drawing.Color.DarkSlateGray;
            this.labelCurrentUser.Location = new System.Drawing.Point(30, 30);
            this.labelCurrentUser.Name = "labelCurrentUser";
            this.labelCurrentUser.Size = new System.Drawing.Size(200, 29);
            this.labelCurrentUser.TabIndex = 8;
            this.labelCurrentUser.Text = "Logged in as: User";
            // 
            // buttonLogout
            // 
            this.buttonLogout.BackColor = System.Drawing.Color.LightCoral;
            this.buttonLogout.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonLogout.Font = new System.Drawing.Font("Microsoft Sans Serif", 12F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonLogout.ForeColor = System.Drawing.Color.White;
            this.buttonLogout.Location = new System.Drawing.Point(30, 70);
            this.buttonLogout.Name = "buttonLogout";
            this.buttonLogout.Size = new System.Drawing.Size(120, 40);
            this.buttonLogout.TabIndex = 9;
            this.buttonLogout.Text = "Logout";
            this.buttonLogout.UseVisualStyleBackColor = false;
            this.buttonLogout.Click += new System.EventHandler(this.buttonLogout_Click);
            // 
            // MainMenu
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 16F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.BackColor = System.Drawing.Color.PeachPuff;
            this.ClientSize = new System.Drawing.Size(1539, 844);
            this.Controls.Add(this.buttonLogout);
            this.Controls.Add(this.labelCurrentUser);
            this.Controls.Add(this.buttonTextToHandwriting);
            this.Controls.Add(this.buttonRecognizeText);
            this.Controls.Add(this.buttonCaptureSamples);
            this.Controls.Add(this.labelTitle);
            this.Font = new System.Drawing.Font("Microsoft Sans Serif", 7.8F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.Name = "MainMenu";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "Handwriting Recognition - Main Menu";
            this.TopMost = true;
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Button buttonRecognizeText;
        private System.Windows.Forms.Button buttonCaptureSamples;
        private System.Windows.Forms.Label labelTitle;
        private System.Windows.Forms.Button buttonTextToHandwriting;
        private System.Windows.Forms.Label labelCurrentUser;
        private System.Windows.Forms.Button buttonLogout;
    }
}
