namespace Handwriting
{
    partial class Login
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
            this.labelTitle = new System.Windows.Forms.Label();
            this.labelSubtitle = new System.Windows.Forms.Label();
            this.panelLogin = new System.Windows.Forms.Panel();
            this.labelSelectProfile = new System.Windows.Forms.Label();
            this.comboBoxProfiles = new System.Windows.Forms.ComboBox();
            this.buttonRefresh = new System.Windows.Forms.Button();
            this.labelOrCreate = new System.Windows.Forms.Label();
            this.labelNewProfile = new System.Windows.Forms.Label();
            this.textBoxNewProfile = new System.Windows.Forms.TextBox();
            this.buttonLogin = new System.Windows.Forms.Button();
            this.buttonCreateAndLogin = new System.Windows.Forms.Button();
            this.labelStatus = new System.Windows.Forms.Label();
            this.panelLogin.SuspendLayout();
            this.SuspendLayout();
            // 
            // labelTitle
            // 
            this.labelTitle.AutoSize = true;
            this.labelTitle.Font = new System.Drawing.Font("Lucida Calligraphy", 42F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelTitle.ForeColor = System.Drawing.Color.DarkSlateBlue;
            this.labelTitle.Location = new System.Drawing.Point(50, 50);
            this.labelTitle.Name = "labelTitle";
            this.labelTitle.Size = new System.Drawing.Size(850, 90);
            this.labelTitle.TabIndex = 0;
            this.labelTitle.Text = "Handwriting Recognition";
            // 
            // labelSubtitle
            // 
            this.labelSubtitle.AutoSize = true;
            this.labelSubtitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 16F, System.Drawing.FontStyle.Italic, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelSubtitle.ForeColor = System.Drawing.Color.SlateGray;
            this.labelSubtitle.Location = new System.Drawing.Point(55, 150);
            this.labelSubtitle.Name = "labelSubtitle";
            this.labelSubtitle.Size = new System.Drawing.Size(400, 31);
            this.labelSubtitle.TabIndex = 1;
            this.labelSubtitle.Text = "Select or create your profile to begin";
            // 
            // panelLogin
            // 
            this.panelLogin.BackColor = System.Drawing.Color.White;
            this.panelLogin.BorderStyle = System.Windows.Forms.BorderStyle.FixedSingle;
            this.panelLogin.Controls.Add(this.labelSelectProfile);
            this.panelLogin.Controls.Add(this.comboBoxProfiles);
            this.panelLogin.Controls.Add(this.buttonRefresh);
            this.panelLogin.Controls.Add(this.labelOrCreate);
            this.panelLogin.Controls.Add(this.labelNewProfile);
            this.panelLogin.Controls.Add(this.textBoxNewProfile);
            this.panelLogin.Controls.Add(this.buttonLogin);
            this.panelLogin.Controls.Add(this.buttonCreateAndLogin);
            this.panelLogin.Location = new System.Drawing.Point(60, 210);
            this.panelLogin.Name = "panelLogin";
            this.panelLogin.Size = new System.Drawing.Size(600, 380);
            this.panelLogin.TabIndex = 2;
            // 
            // labelSelectProfile
            // 
            this.labelSelectProfile.AutoSize = true;
            this.labelSelectProfile.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelSelectProfile.ForeColor = System.Drawing.Color.DarkSlateGray;
            this.labelSelectProfile.Location = new System.Drawing.Point(30, 25);
            this.labelSelectProfile.Name = "labelSelectProfile";
            this.labelSelectProfile.Size = new System.Drawing.Size(239, 29);
            this.labelSelectProfile.TabIndex = 0;
            this.labelSelectProfile.Text = "Select Existing Profile";
            // 
            // comboBoxProfiles
            // 
            this.comboBoxProfiles.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.comboBoxProfiles.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.comboBoxProfiles.FormattingEnabled = true;
            this.comboBoxProfiles.Location = new System.Drawing.Point(35, 65);
            this.comboBoxProfiles.Name = "comboBoxProfiles";
            this.comboBoxProfiles.Size = new System.Drawing.Size(400, 37);
            this.comboBoxProfiles.TabIndex = 1;
            // 
            // buttonRefresh
            // 
            this.buttonRefresh.BackColor = System.Drawing.Color.LightSteelBlue;
            this.buttonRefresh.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonRefresh.Font = new System.Drawing.Font("Microsoft Sans Serif", 10F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonRefresh.Location = new System.Drawing.Point(445, 65);
            this.buttonRefresh.Name = "buttonRefresh";
            this.buttonRefresh.Size = new System.Drawing.Size(110, 37);
            this.buttonRefresh.TabIndex = 2;
            this.buttonRefresh.Text = "↻ Refresh";
            this.buttonRefresh.UseVisualStyleBackColor = false;
            this.buttonRefresh.Click += new System.EventHandler(this.buttonRefresh_Click);
            // 
            // labelOrCreate
            // 
            this.labelOrCreate.AutoSize = true;
            this.labelOrCreate.Font = new System.Drawing.Font("Microsoft Sans Serif", 12F, System.Drawing.FontStyle.Italic, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelOrCreate.ForeColor = System.Drawing.Color.Gray;
            this.labelOrCreate.Location = new System.Drawing.Point(250, 160);
            this.labelOrCreate.Name = "labelOrCreate";
            this.labelOrCreate.Size = new System.Drawing.Size(77, 25);
            this.labelOrCreate.TabIndex = 4;
            this.labelOrCreate.Text = "— OR —";
            // 
            // labelNewProfile
            // 
            this.labelNewProfile.AutoSize = true;
            this.labelNewProfile.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelNewProfile.ForeColor = System.Drawing.Color.DarkSlateGray;
            this.labelNewProfile.Location = new System.Drawing.Point(30, 200);
            this.labelNewProfile.Name = "labelNewProfile";
            this.labelNewProfile.Size = new System.Drawing.Size(212, 29);
            this.labelNewProfile.TabIndex = 5;
            this.labelNewProfile.Text = "Create New Profile";
            // 
            // textBoxNewProfile
            // 
            this.textBoxNewProfile.BorderStyle = System.Windows.Forms.BorderStyle.FixedSingle;
            this.textBoxNewProfile.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.textBoxNewProfile.Location = new System.Drawing.Point(35, 240);
            this.textBoxNewProfile.MaxLength = 50;
            this.textBoxNewProfile.Name = "textBoxNewProfile";
            this.textBoxNewProfile.Size = new System.Drawing.Size(400, 34);
            this.textBoxNewProfile.TabIndex = 6;
            this.textBoxNewProfile.TextChanged += new System.EventHandler(this.textBoxNewProfile_TextChanged);
            // 
            // buttonLogin
            // 
            this.buttonLogin.BackColor = System.Drawing.Color.MediumSeaGreen;
            this.buttonLogin.Enabled = false;
            this.buttonLogin.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonLogin.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonLogin.ForeColor = System.Drawing.Color.White;
            this.buttonLogin.Location = new System.Drawing.Point(35, 115);
            this.buttonLogin.Name = "buttonLogin";
            this.buttonLogin.Size = new System.Drawing.Size(250, 45);
            this.buttonLogin.TabIndex = 3;
            this.buttonLogin.Text = "Login with Profile";
            this.buttonLogin.UseVisualStyleBackColor = false;
            this.buttonLogin.Click += new System.EventHandler(this.buttonLogin_Click);
            // 
            // buttonCreateAndLogin
            // 
            this.buttonCreateAndLogin.BackColor = System.Drawing.Color.SteelBlue;
            this.buttonCreateAndLogin.Enabled = false;
            this.buttonCreateAndLogin.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonCreateAndLogin.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonCreateAndLogin.ForeColor = System.Drawing.Color.White;
            this.buttonCreateAndLogin.Location = new System.Drawing.Point(35, 290);
            this.buttonCreateAndLogin.Name = "buttonCreateAndLogin";
            this.buttonCreateAndLogin.Size = new System.Drawing.Size(250, 45);
            this.buttonCreateAndLogin.TabIndex = 7;
            this.buttonCreateAndLogin.Text = "Create && Login";
            this.buttonCreateAndLogin.UseVisualStyleBackColor = false;
            this.buttonCreateAndLogin.Click += new System.EventHandler(this.buttonCreateAndLogin_Click);
            // 
            // labelStatus
            // 
            this.labelStatus.Font = new System.Drawing.Font("Microsoft Sans Serif", 12F, System.Drawing.FontStyle.Italic, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelStatus.ForeColor = System.Drawing.Color.Gray;
            this.labelStatus.Location = new System.Drawing.Point(60, 610);
            this.labelStatus.Name = "labelStatus";
            this.labelStatus.Size = new System.Drawing.Size(600, 30);
            this.labelStatus.TabIndex = 3;
            this.labelStatus.Text = "Loading profiles...";
            // 
            // Login
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 16F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.BackColor = System.Drawing.Color.AliceBlue;
            this.ClientSize = new System.Drawing.Size(900, 680);
            this.Controls.Add(this.labelStatus);
            this.Controls.Add(this.panelLogin);
            this.Controls.Add(this.labelSubtitle);
            this.Controls.Add(this.labelTitle);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedSingle;
            this.MaximizeBox = false;
            this.Name = "Login";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "Login - Handwriting Recognition";
            this.Load += new System.EventHandler(this.Login_Load);
            this.panelLogin.ResumeLayout(false);
            this.panelLogin.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();
        }

        #endregion

        private System.Windows.Forms.Label labelTitle;
        private System.Windows.Forms.Label labelSubtitle;
        private System.Windows.Forms.Panel panelLogin;
        private System.Windows.Forms.Label labelSelectProfile;
        private System.Windows.Forms.ComboBox comboBoxProfiles;
        private System.Windows.Forms.Button buttonRefresh;
        private System.Windows.Forms.Label labelOrCreate;
        private System.Windows.Forms.Label labelNewProfile;
        private System.Windows.Forms.TextBox textBoxNewProfile;
        private System.Windows.Forms.Button buttonLogin;
        private System.Windows.Forms.Button buttonCreateAndLogin;
        private System.Windows.Forms.Label labelStatus;
    }
}
