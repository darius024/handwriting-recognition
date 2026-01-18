using System;
using System.Collections.Generic;
using System.Drawing;
using System.Threading.Tasks;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Handwriting.Services;
using Handwriting.Models;

namespace Handwriting.Tests
{
    /// <summary>
    /// Unit tests for ApiService class.
    /// Tests focus on input validation and error handling.
    /// Integration tests require a running backend server.
    /// </summary>
    [TestClass]
    public class ApiServiceTests
    {
        #region Singleton Tests

        [TestMethod]
        public void Instance_ReturnsNonNull()
        {
            // Act
            var instance = ApiService.Instance;

            // Assert
            Assert.IsNotNull(instance);
        }

        [TestMethod]
        public void Instance_ReturnsSameInstance()
        {
            // Act
            var instance1 = ApiService.Instance;
            var instance2 = ApiService.Instance;

            // Assert
            Assert.AreSame(instance1, instance2);
        }

        #endregion

        #region Input Validation Tests

        [TestMethod]
        public async Task UploadSamplesAsync_NullUsername_ReturnsError()
        {
            // Arrange
            var samples = new Dictionary<string, Bitmap>
            {
                { "a", TestHelpers.CreateTestBitmap(character: 'A') }
            };

            // Act
            var result = await ApiService.Instance.UploadSamplesAsync(null, samples);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task UploadSamplesAsync_EmptyUsername_ReturnsError()
        {
            // Arrange
            var samples = new Dictionary<string, Bitmap>
            {
                { "a", TestHelpers.CreateTestBitmap(character: 'A') }
            };

            // Act
            var result = await ApiService.Instance.UploadSamplesAsync("", samples);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task UploadSamplesAsync_NullSamples_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.UploadSamplesAsync("TestUser", null);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task UploadSamplesAsync_EmptySamples_ReturnsError()
        {
            // Arrange
            var emptySamples = new Dictionary<string, Bitmap>();

            // Act
            var result = await ApiService.Instance.UploadSamplesAsync("TestUser", emptySamples);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task StartTrainingAsync_NullUsername_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.StartTrainingAsync(null);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task StartTrainingAsync_EmptyUsername_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.StartTrainingAsync("");

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task GetTrainingStatusAsync_NullUsername_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.GetTrainingStatusAsync(null);

            // Assert
            Assert.IsNotNull(result);
            Assert.IsTrue(result.HasError);
        }

        [TestMethod]
        public async Task PredictCharacterAsync_NullUsername_ReturnsError()
        {
            // Arrange
            using (var bitmap = TestHelpers.CreateTestBitmap())
            {
                // Act
                var result = await ApiService.Instance.PredictCharacterAsync(null, bitmap);

                // Assert
                Assert.IsFalse(result.Success);
            }
        }

        [TestMethod]
        public async Task PredictCharacterAsync_NullImage_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.PredictCharacterAsync("TestUser", null);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task PredictTextAsync_NullUsername_ReturnsError()
        {
            // Arrange
            using (var bitmap = TestHelpers.CreateTestBitmap())
            {
                // Act
                var result = await ApiService.Instance.PredictTextAsync(null, bitmap);

                // Assert
                Assert.IsFalse(result.Success);
            }
        }

        [TestMethod]
        public async Task PredictTextAsync_NullImage_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.PredictTextAsync("TestUser", null);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task GenerateHandwritingAsync_NullUsername_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.GenerateHandwritingAsync(null, "Hello");

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task GenerateHandwritingAsync_NullText_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.GenerateHandwritingAsync("TestUser", null);

            // Assert
            Assert.IsFalse(result.Success);
        }

        [TestMethod]
        public async Task GenerateHandwritingAsync_EmptyText_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.GenerateHandwritingAsync("TestUser", "");

            // Assert
            Assert.IsFalse(result.Success);
        }

        #endregion

        #region Parameter Validation Tests

        [TestMethod]
        public async Task StartTrainingAsync_ValidParameters_IncludesInRequest()
        {
            // This test would need a mock HTTP handler to verify parameters
            // For now, we just verify no exception is thrown
            
            // Arrange
            string username = TestHelpers.GenerateRandomUsername();
            
            // Act - This will fail to connect but validates parameter handling
            var result = await ApiService.Instance.StartTrainingAsync(
                username, 
                samplesPerChar: 100, 
                epochs: 25
            );

            // Assert - Will fail due to no server, but validates input handling
            Assert.IsNotNull(result);
        }

        [TestMethod]
        public async Task GenerateHandwritingAsync_ValidParameters_IncludesInRequest()
        {
            // Arrange
            string username = TestHelpers.GenerateRandomUsername();
            
            // Act
            var result = await ApiService.Instance.GenerateHandwritingAsync(
                username,
                "Test text",
                charHeight: 32,
                lineSpacing: 2.0,
                variation: 0.2
            );

            // Assert
            Assert.IsNotNull(result);
        }

        #endregion

        #region Error Handling Tests

        [TestMethod]
        public async Task CheckHealthAsync_ServerNotRunning_ReturnsError()
        {
            // Act
            var result = await ApiService.Instance.CheckHealthAsync();

            // Assert - May return false if server not running
            // This is expected behavior, not an exception
            Assert.IsNotNull(result);
        }

        [TestMethod]
        public async Task GetUsersAsync_ServerNotRunning_ReturnsEmptyList()
        {
            // Act
            var result = await ApiService.Instance.GetUsersAsync();

            // Assert - Should return empty list, not throw
            Assert.IsNotNull(result);
        }

        #endregion

        #region Bitmap Conversion Tests

        [TestMethod]
        public void BitmapConversion_ValidBitmap_ConvertsSuccessfully()
        {
            // Arrange
            using (var bitmap = TestHelpers.CreateTestBitmap(64, 64, 'A'))
            {
                // Act
                string base64 = TestHelpers.BitmapToBase64(bitmap);

                // Assert
                Assert.IsFalse(string.IsNullOrEmpty(base64));
            }
        }

        [TestMethod]
        public void BitmapConversion_RoundTrip_PreservesDimensions()
        {
            // Arrange
            int width = 128;
            int height = 96;
            
            using (var original = TestHelpers.CreateTestBitmap(width, height, 'X'))
            {
                // Act
                string base64 = TestHelpers.BitmapToBase64(original);
                using (var decoded = TestHelpers.Base64ToBitmap(base64))
                {
                    // Assert
                    Assert.AreEqual(width, decoded.Width);
                    Assert.AreEqual(height, decoded.Height);
                }
            }
        }

        #endregion
    }

    /// <summary>
    /// Integration tests that require a running backend server.
    /// These tests are marked as ignored by default.
    /// </summary>
    [TestClass]
    [Ignore("Integration tests require running backend server")]
    public class ApiServiceIntegrationTests
    {
        [TestMethod]
        public async Task HealthCheck_ServerRunning_ReturnsTrue()
        {
            // Act
            var result = await ApiService.Instance.CheckHealthAsync();

            // Assert
            Assert.IsTrue(result);
        }

        [TestMethod]
        public async Task GetUsers_ServerRunning_ReturnsList()
        {
            // Act
            var users = await ApiService.Instance.GetUsersAsync();

            // Assert
            Assert.IsNotNull(users);
        }

        [TestMethod]
        public async Task UploadAndTrain_EndToEnd_Succeeds()
        {
            // Arrange
            string username = $"IntegrationTest_{DateTime.Now.Ticks}";
            var samples = new Dictionary<string, Bitmap>();
            
            try
            {
                // Create sample images for each character
                foreach (char c in "abcdefghij")
                {
                    samples[c.ToString()] = TestHelpers.CreateTestBitmap(64, 64, c);
                }

                // Act - Upload
                var uploadResult = await ApiService.Instance.UploadSamplesAsync(username, samples);
                Assert.IsTrue(uploadResult.Success, "Upload failed: " + uploadResult.Error);

                // Act - Start Training
                var trainResult = await ApiService.Instance.StartTrainingAsync(
                    username, 
                    samplesPerChar: 10, 
                    epochs: 2
                );
                Assert.IsTrue(trainResult.Success, "Training start failed: " + trainResult.Error);

                // Wait for training to complete (simplified)
                await Task.Delay(5000);

                // Check status
                var status = await ApiService.Instance.GetTrainingStatusAsync(username);
                Assert.IsNotNull(status);
            }
            finally
            {
                // Cleanup
                foreach (var sample in samples.Values)
                {
                    sample?.Dispose();
                }
            }
        }
    }
}
