using System;
using System.Configuration;

namespace Handwriting.Config
{
    /// <summary>
    /// Centralized application configuration.
    /// Reads settings from App.config and provides typed access.
    /// </summary>
    public static class AppSettings
    {
        #region API Settings

        /// <summary>
        /// Base URL for the ML backend API.
        /// </summary>
        public static string ApiBaseUrl => 
            GetSetting("ApiBaseUrl", "http://localhost:5000");

        /// <summary>
        /// API request timeout in minutes.
        /// </summary>
        public static int ApiTimeoutMinutes => 
            GetIntSetting("ApiTimeoutMinutes", 30);

        /// <summary>
        /// API timeout as TimeSpan.
        /// </summary>
        public static TimeSpan ApiTimeout => 
            TimeSpan.FromMinutes(ApiTimeoutMinutes);

        #endregion

        #region Training Settings

        /// <summary>
        /// Default number of augmented samples to generate per character.
        /// </summary>
        public static int DefaultSamplesPerChar => 
            GetIntSetting("DefaultSamplesPerChar", 200);

        /// <summary>
        /// Default number of training epochs.
        /// </summary>
        public static int DefaultEpochs => 
            GetIntSetting("DefaultEpochs", 50);

        /// <summary>
        /// Interval between training status polls (milliseconds).
        /// </summary>
        public static int TrainingPollInterval => 
            GetIntSetting("TrainingPollInterval", 2000);

        #endregion

        #region UI Settings

        /// <summary>
        /// Default pen width for drawing.
        /// </summary>
        public static int PenWidth => 
            GetIntSetting("PenWidth", 3);

        #endregion

        #region Helper Methods

        private static string GetSetting(string key, string defaultValue)
        {
            var value = ConfigurationManager.AppSettings[key];
            return string.IsNullOrEmpty(value) ? defaultValue : value;
        }

        private static int GetIntSetting(string key, int defaultValue)
        {
            var value = ConfigurationManager.AppSettings[key];
            return int.TryParse(value, out int result) ? result : defaultValue;
        }

        #endregion
    }
}
