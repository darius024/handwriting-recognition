namespace Handwriting
{
    partial class TextToHandwriting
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
            this.labelProfile = new System.Windows.Forms.Label();
            this.comboBoxProfile = new System.Windows.Forms.ComboBox();
            this.buttonRefreshProfiles = new System.Windows.Forms.Button();
            this.labelInputText = new System.Windows.Forms.Label();
            this.textBoxInput = new System.Windows.Forms.TextBox();
            this.panelSettings = new System.Windows.Forms.Panel();
            this.labelCharHeight = new System.Windows.Forms.Label();
            this.numericCharHeight = new System.Windows.Forms.NumericUpDown();
            this.labelLineSpacing = new System.Windows.Forms.Label();
            this.numericLineSpacing = new System.Windows.Forms.NumericUpDown();
            this.labelVariation = new System.Windows.Forms.Label();
            this.trackBarVariation = new System.Windows.Forms.TrackBar();
            this.labelVariationValue = new System.Windows.Forms.Label();
            this.buttonGenerate = new System.Windows.Forms.Button();
            this.pictureBoxOutput = new System.Windows.Forms.PictureBox();
            this.buttonSave = new System.Windows.Forms.Button();
            this.buttonCopy = new System.Windows.Forms.Button();
            this.buttonGoBack = new System.Windows.Forms.Button();
            this.labelStatus = new System.Windows.Forms.Label();
            this.progressBar = new System.Windows.Forms.ProgressBar();
            this.labelOutputInfo = new System.Windows.Forms.Label();
            this.panelSettings.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.numericCharHeight)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numericLineSpacing)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.trackBarVariation)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.pictureBoxOutput)).BeginInit();
            this.SuspendLayout();
            // 
            // labelTitle
            // 
            this.labelTitle.AutoSize = true;
            this.labelTitle.Font = new System.Drawing.Font("Lucida Calligraphy", 28F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelTitle.ForeColor = System.Drawing.Color.DarkSlateBlue;
            this.labelTitle.Location = new System.Drawing.Point(30, 20);
            this.labelTitle.Name = "labelTitle";
            this.labelTitle.Size = new System.Drawing.Size(520, 62);
            this.labelTitle.TabIndex = 0;
            this.labelTitle.Text = "Text to Handwriting";
            // 
            // labelProfile
            // 
            this.labelProfile.AutoSize = true;
            this.labelProfile.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelProfile.Location = new System.Drawing.Point(35, 100);
            this.labelProfile.Name = "labelProfile";
            this.labelProfile.Size = new System.Drawing.Size(159, 29);
            this.labelProfile.TabIndex = 1;
            this.labelProfile.Text = "Select Profile:";
            // 
            // comboBoxProfile
            // 
            this.comboBoxProfile.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.comboBoxProfile.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.comboBoxProfile.FormattingEnabled = true;
            this.comboBoxProfile.Location = new System.Drawing.Point(200, 97);
            this.comboBoxProfile.Name = "comboBoxProfile";
            this.comboBoxProfile.Size = new System.Drawing.Size(300, 37);
            this.comboBoxProfile.TabIndex = 2;
            this.comboBoxProfile.SelectedIndexChanged += new System.EventHandler(this.comboBoxProfile_SelectedIndexChanged);
            // 
            // buttonRefreshProfiles
            // 
            this.buttonRefreshProfiles.BackColor = System.Drawing.Color.LightSteelBlue;
            this.buttonRefreshProfiles.Font = new System.Drawing.Font("Microsoft Sans Serif", 10F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonRefreshProfiles.Location = new System.Drawing.Point(510, 97);
            this.buttonRefreshProfiles.Name = "buttonRefreshProfiles";
            this.buttonRefreshProfiles.Size = new System.Drawing.Size(100, 37);
            this.buttonRefreshProfiles.TabIndex = 3;
            this.buttonRefreshProfiles.Text = "Refresh";
            this.buttonRefreshProfiles.UseVisualStyleBackColor = false;
            this.buttonRefreshProfiles.Click += new System.EventHandler(this.buttonRefreshProfiles_Click);
            // 
            // labelInputText
            // 
            this.labelInputText.AutoSize = true;
            this.labelInputText.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelInputText.Location = new System.Drawing.Point(35, 150);
            this.labelInputText.Name = "labelInputText";
            this.labelInputText.Size = new System.Drawing.Size(218, 29);
            this.labelInputText.TabIndex = 4;
            this.labelInputText.Text = "Enter Text to Convert:";
            // 
            // textBoxInput
            // 
            this.textBoxInput.AcceptsReturn = true;
            this.textBoxInput.AcceptsTab = true;
            this.textBoxInput.BorderStyle = System.Windows.Forms.BorderStyle.FixedSingle;
            this.textBoxInput.Font = new System.Drawing.Font("Consolas", 14F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.textBoxInput.Location = new System.Drawing.Point(40, 185);
            this.textBoxInput.Multiline = true;
            this.textBoxInput.Name = "textBoxInput";
            this.textBoxInput.ScrollBars = System.Windows.Forms.ScrollBars.Both;
            this.textBoxInput.Size = new System.Drawing.Size(570, 280);
            this.textBoxInput.TabIndex = 5;
            this.textBoxInput.Text = "Hello World!\r\nThis is my handwriting.";
            this.textBoxInput.TextChanged += new System.EventHandler(this.textBoxInput_TextChanged);
            // 
            // panelSettings
            // 
            this.panelSettings.BackColor = System.Drawing.Color.WhiteSmoke;
            this.panelSettings.BorderStyle = System.Windows.Forms.BorderStyle.FixedSingle;
            this.panelSettings.Controls.Add(this.labelCharHeight);
            this.panelSettings.Controls.Add(this.numericCharHeight);
            this.panelSettings.Controls.Add(this.labelLineSpacing);
            this.panelSettings.Controls.Add(this.numericLineSpacing);
            this.panelSettings.Controls.Add(this.labelVariation);
            this.panelSettings.Controls.Add(this.trackBarVariation);
            this.panelSettings.Controls.Add(this.labelVariationValue);
            this.panelSettings.Location = new System.Drawing.Point(40, 480);
            this.panelSettings.Name = "panelSettings";
            this.panelSettings.Size = new System.Drawing.Size(570, 120);
            this.panelSettings.TabIndex = 6;
            // 
            // labelCharHeight
            // 
            this.labelCharHeight.AutoSize = true;
            this.labelCharHeight.Font = new System.Drawing.Font("Microsoft Sans Serif", 11F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelCharHeight.Location = new System.Drawing.Point(10, 15);
            this.labelCharHeight.Name = "labelCharHeight";
            this.labelCharHeight.Size = new System.Drawing.Size(150, 24);
            this.labelCharHeight.TabIndex = 0;
            this.labelCharHeight.Text = "Character Height:";
            // 
            // numericCharHeight
            // 
            this.numericCharHeight.Font = new System.Drawing.Font("Microsoft Sans Serif", 11F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.numericCharHeight.Location = new System.Drawing.Point(170, 12);
            this.numericCharHeight.Maximum = new decimal(new int[] { 256, 0, 0, 0 });
            this.numericCharHeight.Minimum = new decimal(new int[] { 24, 0, 0, 0 });
            this.numericCharHeight.Name = "numericCharHeight";
            this.numericCharHeight.Size = new System.Drawing.Size(80, 28);
            this.numericCharHeight.TabIndex = 1;
            this.numericCharHeight.Value = new decimal(new int[] { 64, 0, 0, 0 });
            // 
            // labelLineSpacing
            // 
            this.labelLineSpacing.AutoSize = true;
            this.labelLineSpacing.Font = new System.Drawing.Font("Microsoft Sans Serif", 11F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelLineSpacing.Location = new System.Drawing.Point(280, 15);
            this.labelLineSpacing.Name = "labelLineSpacing";
            this.labelLineSpacing.Size = new System.Drawing.Size(125, 24);
            this.labelLineSpacing.TabIndex = 2;
            this.labelLineSpacing.Text = "Line Spacing:";
            // 
            // numericLineSpacing
            // 
            this.numericLineSpacing.DecimalPlaces = 1;
            this.numericLineSpacing.Font = new System.Drawing.Font("Microsoft Sans Serif", 11F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.numericLineSpacing.Increment = new decimal(new int[] { 1, 0, 0, 65536 });
            this.numericLineSpacing.Location = new System.Drawing.Point(410, 12);
            this.numericLineSpacing.Maximum = new decimal(new int[] { 30, 0, 0, 65536 });
            this.numericLineSpacing.Minimum = new decimal(new int[] { 10, 0, 0, 65536 });
            this.numericLineSpacing.Name = "numericLineSpacing";
            this.numericLineSpacing.Size = new System.Drawing.Size(80, 28);
            this.numericLineSpacing.TabIndex = 3;
            this.numericLineSpacing.Value = new decimal(new int[] { 15, 0, 0, 65536 });
            // 
            // labelVariation
            // 
            this.labelVariation.AutoSize = true;
            this.labelVariation.Font = new System.Drawing.Font("Microsoft Sans Serif", 11F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelVariation.Location = new System.Drawing.Point(10, 65);
            this.labelVariation.Name = "labelVariation";
            this.labelVariation.Size = new System.Drawing.Size(218, 24);
            this.labelVariation.TabIndex = 4;
            this.labelVariation.Text = "Natural Variation (0-100):";
            // 
            // trackBarVariation
            // 
            this.trackBarVariation.LargeChange = 10;
            this.trackBarVariation.Location = new System.Drawing.Point(230, 55);
            this.trackBarVariation.Maximum = 100;
            this.trackBarVariation.Name = "trackBarVariation";
            this.trackBarVariation.Size = new System.Drawing.Size(260, 56);
            this.trackBarVariation.SmallChange = 5;
            this.trackBarVariation.TabIndex = 5;
            this.trackBarVariation.TickFrequency = 10;
            this.trackBarVariation.Value = 15;
            this.trackBarVariation.Scroll += new System.EventHandler(this.trackBarVariation_Scroll);
            // 
            // labelVariationValue
            // 
            this.labelVariationValue.AutoSize = true;
            this.labelVariationValue.Font = new System.Drawing.Font("Microsoft Sans Serif", 11F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelVariationValue.Location = new System.Drawing.Point(495, 65);
            this.labelVariationValue.Name = "labelVariationValue";
            this.labelVariationValue.Size = new System.Drawing.Size(50, 24);
            this.labelVariationValue.TabIndex = 6;
            this.labelVariationValue.Text = "15%";
            // 
            // buttonGenerate
            // 
            this.buttonGenerate.BackColor = System.Drawing.Color.MediumSeaGreen;
            this.buttonGenerate.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonGenerate.Font = new System.Drawing.Font("Lucida Handwriting", 16F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonGenerate.ForeColor = System.Drawing.Color.White;
            this.buttonGenerate.Location = new System.Drawing.Point(40, 615);
            this.buttonGenerate.Name = "buttonGenerate";
            this.buttonGenerate.Size = new System.Drawing.Size(280, 60);
            this.buttonGenerate.TabIndex = 7;
            this.buttonGenerate.Text = "✍ Generate";
            this.buttonGenerate.UseVisualStyleBackColor = false;
            this.buttonGenerate.Click += new System.EventHandler(this.buttonGenerate_Click);
            // 
            // pictureBoxOutput
            // 
            this.pictureBoxOutput.BackColor = System.Drawing.Color.White;
            this.pictureBoxOutput.BorderStyle = System.Windows.Forms.BorderStyle.FixedSingle;
            this.pictureBoxOutput.Location = new System.Drawing.Point(650, 100);
            this.pictureBoxOutput.Name = "pictureBoxOutput";
            this.pictureBoxOutput.Size = new System.Drawing.Size(800, 500);
            this.pictureBoxOutput.SizeMode = System.Windows.Forms.PictureBoxSizeMode.Zoom;
            this.pictureBoxOutput.TabIndex = 8;
            this.pictureBoxOutput.TabStop = false;
            // 
            // buttonSave
            // 
            this.buttonSave.BackColor = System.Drawing.Color.SteelBlue;
            this.buttonSave.Enabled = false;
            this.buttonSave.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonSave.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonSave.ForeColor = System.Drawing.Color.White;
            this.buttonSave.Location = new System.Drawing.Point(650, 615);
            this.buttonSave.Name = "buttonSave";
            this.buttonSave.Size = new System.Drawing.Size(200, 60);
            this.buttonSave.TabIndex = 9;
            this.buttonSave.Text = "💾 Save Image";
            this.buttonSave.UseVisualStyleBackColor = false;
            this.buttonSave.Click += new System.EventHandler(this.buttonSave_Click);
            // 
            // buttonCopy
            // 
            this.buttonCopy.BackColor = System.Drawing.Color.SlateGray;
            this.buttonCopy.Enabled = false;
            this.buttonCopy.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.buttonCopy.Font = new System.Drawing.Font("Microsoft Sans Serif", 14F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonCopy.ForeColor = System.Drawing.Color.White;
            this.buttonCopy.Location = new System.Drawing.Point(870, 615);
            this.buttonCopy.Name = "buttonCopy";
            this.buttonCopy.Size = new System.Drawing.Size(250, 60);
            this.buttonCopy.TabIndex = 10;
            this.buttonCopy.Text = "📋 Copy to Clipboard";
            this.buttonCopy.UseVisualStyleBackColor = false;
            this.buttonCopy.Click += new System.EventHandler(this.buttonCopy_Click);
            // 
            // buttonGoBack
            // 
            this.buttonGoBack.BackColor = System.Drawing.Color.Khaki;
            this.buttonGoBack.Font = new System.Drawing.Font("Lucida Bright", 18F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.buttonGoBack.Location = new System.Drawing.Point(330, 615);
            this.buttonGoBack.Name = "buttonGoBack";
            this.buttonGoBack.Size = new System.Drawing.Size(280, 60);
            this.buttonGoBack.TabIndex = 11;
            this.buttonGoBack.Text = "← Go Back";
            this.buttonGoBack.UseVisualStyleBackColor = false;
            this.buttonGoBack.Click += new System.EventHandler(this.buttonGoBack_Click);
            // 
            // labelStatus
            // 
            this.labelStatus.Font = new System.Drawing.Font("Microsoft Sans Serif", 12F, System.Drawing.FontStyle.Italic, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelStatus.ForeColor = System.Drawing.Color.Gray;
            this.labelStatus.Location = new System.Drawing.Point(650, 30);
            this.labelStatus.Name = "labelStatus";
            this.labelStatus.Size = new System.Drawing.Size(800, 30);
            this.labelStatus.TabIndex = 12;
            this.labelStatus.Text = "Select a profile and enter text to generate handwriting";
            // 
            // progressBar
            // 
            this.progressBar.Location = new System.Drawing.Point(650, 65);
            this.progressBar.MarqueeAnimationSpeed = 30;
            this.progressBar.Name = "progressBar";
            this.progressBar.Size = new System.Drawing.Size(800, 25);
            this.progressBar.Style = System.Windows.Forms.ProgressBarStyle.Marquee;
            this.progressBar.TabIndex = 13;
            this.progressBar.Visible = false;
            // 
            // labelOutputInfo
            // 
            this.labelOutputInfo.Font = new System.Drawing.Font("Microsoft Sans Serif", 10F, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.labelOutputInfo.ForeColor = System.Drawing.Color.DimGray;
            this.labelOutputInfo.Location = new System.Drawing.Point(1140, 615);
            this.labelOutputInfo.Name = "labelOutputInfo";
            this.labelOutputInfo.Size = new System.Drawing.Size(310, 60);
            this.labelOutputInfo.TabIndex = 14;
            this.labelOutputInfo.Text = "";
            this.labelOutputInfo.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // TextToHandwriting
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 16F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.BackColor = System.Drawing.Color.Lavender;
            this.ClientSize = new System.Drawing.Size(1500, 700);
            this.Controls.Add(this.labelOutputInfo);
            this.Controls.Add(this.progressBar);
            this.Controls.Add(this.labelStatus);
            this.Controls.Add(this.buttonGoBack);
            this.Controls.Add(this.buttonCopy);
            this.Controls.Add(this.buttonSave);
            this.Controls.Add(this.pictureBoxOutput);
            this.Controls.Add(this.buttonGenerate);
            this.Controls.Add(this.panelSettings);
            this.Controls.Add(this.textBoxInput);
            this.Controls.Add(this.labelInputText);
            this.Controls.Add(this.buttonRefreshProfiles);
            this.Controls.Add(this.comboBoxProfile);
            this.Controls.Add(this.labelProfile);
            this.Controls.Add(this.labelTitle);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedSingle;
            this.MaximizeBox = false;
            this.Name = "TextToHandwriting";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "Text to Handwriting Generator";
            this.Load += new System.EventHandler(this.TextToHandwriting_Load);
            this.panelSettings.ResumeLayout(false);
            this.panelSettings.PerformLayout();
            ((System.ComponentModel.ISupportInitialize)(this.numericCharHeight)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numericLineSpacing)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.trackBarVariation)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.pictureBoxOutput)).EndInit();
            this.ResumeLayout(false);
            this.PerformLayout();
        }

        #endregion

        private System.Windows.Forms.Label labelTitle;
        private System.Windows.Forms.Label labelProfile;
        private System.Windows.Forms.ComboBox comboBoxProfile;
        private System.Windows.Forms.Button buttonRefreshProfiles;
        private System.Windows.Forms.Label labelInputText;
        private System.Windows.Forms.TextBox textBoxInput;
        private System.Windows.Forms.Panel panelSettings;
        private System.Windows.Forms.Label labelCharHeight;
        private System.Windows.Forms.NumericUpDown numericCharHeight;
        private System.Windows.Forms.Label labelLineSpacing;
        private System.Windows.Forms.NumericUpDown numericLineSpacing;
        private System.Windows.Forms.Label labelVariation;
        private System.Windows.Forms.TrackBar trackBarVariation;
        private System.Windows.Forms.Label labelVariationValue;
        private System.Windows.Forms.Button buttonGenerate;
        private System.Windows.Forms.PictureBox pictureBoxOutput;
        private System.Windows.Forms.Button buttonSave;
        private System.Windows.Forms.Button buttonCopy;
        private System.Windows.Forms.Button buttonGoBack;
        private System.Windows.Forms.Label labelStatus;
        private System.Windows.Forms.ProgressBar progressBar;
        private System.Windows.Forms.Label labelOutputInfo;
    }
}
