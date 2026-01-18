using System;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Handwriting.Config;

namespace Handwriting.Tests
{
    /// <summary>
    /// Unit tests for AppSettings configuration class.
    /// </summary>
    [TestClass]
    public class AppSettingsTests
    {
        #region API Configuration Tests

        [TestMethod]
        public void ApiBaseUrl_ReturnsNonEmpty()
        {
            // Act
            var url = AppSettings.ApiBaseUrl;

            // Assert
            Assert.IsFalse(string.IsNullOrEmpty(url));
        }

        [TestMethod]
        public void ApiBaseUrl_IsValidUrl()
        {
            // Act
            var url = AppSettings.ApiBaseUrl;

            // Assert
            Assert.IsTrue(Uri.TryCreate(url, UriKind.Absolute, out var uri));
            Assert.IsTrue(uri.Scheme == "http" || uri.Scheme == "https");
        }

        [TestMethod]
        public void ApiBaseUrl_NoTrailingSlash()
        {
            // Act
            var url = AppSettings.ApiBaseUrl;

            // Assert
            Assert.IsFalse(url.EndsWith("/"), "API URL should not end with trailing slash");
        }

        [TestMethod]
        public void ApiTimeoutMinutes_PositiveValue()
        {
            // Act
            var timeout = AppSettings.ApiTimeoutMinutes;

            // Assert
            Assert.IsTrue(timeout > 0, "Timeout should be positive");
        }

        [TestMethod]
        public void ApiTimeoutMinutes_ReasonableValue()
        {
            // Act
            var timeout = AppSettings.ApiTimeoutMinutes;

            // Assert
            Assert.IsTrue(timeout >= 1, "Timeout should be at least 1 minute");
            Assert.IsTrue(timeout <= 120, "Timeout should not exceed 2 hours");
        }

        #endregion

        #region Training Configuration Tests

        [TestMethod]
        public void DefaultSamplesPerChar_PositiveValue()
        {
            // Act
            var samples = AppSettings.DefaultSamplesPerChar;

            // Assert
            Assert.IsTrue(samples > 0, "Samples per char should be positive");
        }

        [TestMethod]
        public void DefaultSamplesPerChar_ReasonableValue()
        {
            // Act
            var samples = AppSettings.DefaultSamplesPerChar;

            // Assert
            Assert.IsTrue(samples >= 10, "Should have at least 10 samples per char");
            Assert.IsTrue(samples <= 1000, "Samples should not exceed 1000 per char");
        }

        [TestMethod]
        public void DefaultEpochs_PositiveValue()
        {
            // Act
            var epochs = AppSettings.DefaultEpochs;

            // Assert
            Assert.IsTrue(epochs > 0, "Epochs should be positive");
        }

        [TestMethod]
        public void DefaultEpochs_ReasonableValue()
        {
            // Act
            var epochs = AppSettings.DefaultEpochs;

            // Assert
            Assert.IsTrue(epochs >= 5, "Should have at least 5 epochs");
            Assert.IsTrue(epochs <= 500, "Epochs should not exceed 500");
        }

        #endregion

        #region Polling Configuration Tests

        [TestMethod]
        public void TrainingPollInterval_PositiveValue()
        {
            // Act
            var interval = AppSettings.TrainingPollInterval;

            // Assert
            Assert.IsTrue(interval > 0, "Poll interval should be positive");
        }

        [TestMethod]
        public void TrainingPollInterval_ReasonableValue()
        {
            // Act
            var interval = AppSettings.TrainingPollInterval;

            // Assert
            Assert.IsTrue(interval >= 500, "Poll interval should be at least 500ms");
            Assert.IsTrue(interval <= 30000, "Poll interval should not exceed 30 seconds");
        }

        #endregion

        #region UI Configuration Tests

        [TestMethod]
        public void PenWidth_PositiveValue()
        {
            // Act
            var width = AppSettings.PenWidth;

            // Assert
            Assert.IsTrue(width > 0, "Pen width should be positive");
        }

        [TestMethod]
        public void PenWidth_ReasonableValue()
        {
            // Act
            var width = AppSettings.PenWidth;

            // Assert
            Assert.IsTrue(width >= 1, "Pen width should be at least 1");
            Assert.IsTrue(width <= 20, "Pen width should not exceed 20");
        }

        #endregion

        #region Default Value Tests

        [TestMethod]
        public void AllSettings_HaveValidDefaults()
        {
            // This test ensures all settings can be read without exceptions
            // and have valid default values if config file is missing

            // Act & Assert - Should not throw
            var url = AppSettings.ApiBaseUrl;
            Assert.IsNotNull(url);

            var timeout = AppSettings.ApiTimeoutMinutes;
            Assert.IsTrue(timeout >= 0);

            var samples = AppSettings.DefaultSamplesPerChar;
            Assert.IsTrue(samples >= 0);

            var epochs = AppSettings.DefaultEpochs;
            Assert.IsTrue(epochs >= 0);

            var pollInterval = AppSettings.TrainingPollInterval;
            Assert.IsTrue(pollInterval >= 0);

            var penWidth = AppSettings.PenWidth;
            Assert.IsTrue(penWidth >= 0);
        }

        #endregion

        #region Configuration Consistency Tests

        [TestMethod]
        public void ApiUrl_MatchesDefaultPort()
        {
            // Act
            var url = AppSettings.ApiBaseUrl;
            var uri = new Uri(url);

            // Assert - Default port should be 5000 for Flask
            if (uri.Port != 80 && uri.Port != 443)
            {
                Assert.AreEqual(5000, uri.Port, "Default API port should be 5000");
            }
        }

        [TestMethod]
        public void PollInterval_LessThanTimeout()
        {
            // Act
            var pollInterval = AppSettings.TrainingPollInterval;
            var timeoutMs = AppSettings.ApiTimeoutMinutes * 60 * 1000;

            // Assert
            Assert.IsTrue(pollInterval < timeoutMs, 
                "Poll interval should be less than total timeout");
        }

        #endregion
    }
}
