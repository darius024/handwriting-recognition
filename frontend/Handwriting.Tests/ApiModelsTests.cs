using System;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Handwriting.Models;

namespace Handwriting.Tests
{
    /// <summary>
    /// Unit tests for API model classes.
    /// </summary>
    [TestClass]
    public class ApiModelsTests
    {
        #region ApiResponse Tests

        [TestMethod]
        public void ApiResponse_Success_PropertiesSetCorrectly()
        {
            // Arrange & Act
            var response = new ApiResponse
            {
                Success = true,
                Message = "Operation completed",
                Error = null
            };

            // Assert
            Assert.IsTrue(response.Success);
            Assert.AreEqual("Operation completed", response.Message);
            Assert.IsNull(response.Error);
        }

        [TestMethod]
        public void ApiResponse_Failure_PropertiesSetCorrectly()
        {
            // Arrange & Act
            var response = new ApiResponse
            {
                Success = false,
                Message = null,
                Error = "Something went wrong"
            };

            // Assert
            Assert.IsFalse(response.Success);
            Assert.AreEqual("Something went wrong", response.Error);
        }

        [TestMethod]
        public void ApiResponse_CreateSuccess_ReturnsSuccessResponse()
        {
            // Act
            var response = ApiResponse.CreateSuccess("Test message");

            // Assert
            Assert.IsTrue(response.Success);
            Assert.AreEqual("Test message", response.Message);
            Assert.IsNull(response.Error);
        }

        [TestMethod]
        public void ApiResponse_CreateError_ReturnsErrorResponse()
        {
            // Act
            var response = ApiResponse.CreateError("Test error");

            // Assert
            Assert.IsFalse(response.Success);
            Assert.AreEqual("Test error", response.Error);
        }

        #endregion

        #region TrainingStatus Tests

        [TestMethod]
        public void TrainingStatus_IsTraining_ReturnsTrueForGeneratingDataset()
        {
            // Arrange
            var status = new TrainingStatus { Status = "generating_dataset" };

            // Assert
            Assert.IsTrue(status.IsTraining);
        }

        [TestMethod]
        public void TrainingStatus_IsTraining_ReturnsTrueForTraining()
        {
            // Arrange
            var status = new TrainingStatus { Status = "training" };

            // Assert
            Assert.IsTrue(status.IsTraining);
        }

        [TestMethod]
        public void TrainingStatus_IsTraining_ReturnsFalseForCompleted()
        {
            // Arrange
            var status = new TrainingStatus { Status = "completed" };

            // Assert
            Assert.IsFalse(status.IsTraining);
        }

        [TestMethod]
        public void TrainingStatus_IsCompleted_ReturnsTrueForCompleted()
        {
            // Arrange
            var status = new TrainingStatus { Status = "completed" };

            // Assert
            Assert.IsTrue(status.IsCompleted);
        }

        [TestMethod]
        public void TrainingStatus_IsCompleted_ReturnsTrueForReady()
        {
            // Arrange
            var status = new TrainingStatus { Status = "ready" };

            // Assert
            Assert.IsTrue(status.IsCompleted);
        }

        [TestMethod]
        public void TrainingStatus_HasError_ReturnsTrueForError()
        {
            // Arrange
            var status = new TrainingStatus { Status = "error" };

            // Assert
            Assert.IsTrue(status.HasError);
        }

        [TestMethod]
        public void TrainingStatus_HasError_ReturnsFalseForSuccess()
        {
            // Arrange
            var status = new TrainingStatus { Status = "completed" };

            // Assert
            Assert.IsFalse(status.HasError);
        }

        [TestMethod]
        public void TrainingStatus_Properties_SetCorrectly()
        {
            // Arrange
            var status = new TrainingStatus
            {
                Username = "TestUser",
                Status = "training",
                Progress = 50,
                Message = "Training in progress",
                ModelExists = false
            };

            // Assert
            Assert.AreEqual("TestUser", status.Username);
            Assert.AreEqual("training", status.Status);
            Assert.AreEqual(50, status.Progress);
            Assert.AreEqual("Training in progress", status.Message);
            Assert.IsFalse(status.ModelExists);
        }

        #endregion

        #region PredictionResult Tests

        [TestMethod]
        public void PredictionResult_Success_PropertiesSetCorrectly()
        {
            // Arrange
            var result = new PredictionResult
            {
                Success = true,
                Character = "A",
                Confidence = 0.95
            };

            // Assert
            Assert.IsTrue(result.Success);
            Assert.AreEqual("A", result.Character);
            Assert.AreEqual(0.95, result.Confidence, 0.001);
        }

        [TestMethod]
        public void PredictionResult_CreateError_ReturnsErrorResult()
        {
            // Act
            var result = PredictionResult.CreateError("Prediction failed");

            // Assert
            Assert.IsFalse(result.Success);
            Assert.AreEqual("Prediction failed", result.Error);
        }

        [TestMethod]
        public void PredictionResult_Confidence_InValidRange()
        {
            // Arrange
            var result = new PredictionResult { Confidence = 0.87 };

            // Assert
            Assert.IsTrue(result.Confidence >= 0.0);
            Assert.IsTrue(result.Confidence <= 1.0);
        }

        #endregion

        #region TextPredictionResult Tests

        [TestMethod]
        public void TextPredictionResult_Success_PropertiesSetCorrectly()
        {
            // Arrange
            var result = new TextPredictionResult
            {
                Success = true,
                Text = "Hello World"
            };

            // Assert
            Assert.IsTrue(result.Success);
            Assert.AreEqual("Hello World", result.Text);
        }

        [TestMethod]
        public void TextPredictionResult_CreateError_ReturnsErrorResult()
        {
            // Act
            var result = TextPredictionResult.CreateError("Text recognition failed");

            // Assert
            Assert.IsFalse(result.Success);
            Assert.AreEqual("Text recognition failed", result.Error);
        }

        [TestMethod]
        public void TextPredictionResult_EmptyText_IsValid()
        {
            // Arrange
            var result = new TextPredictionResult
            {
                Success = true,
                Text = ""
            };

            // Assert
            Assert.IsTrue(result.Success);
            Assert.AreEqual("", result.Text);
        }

        #endregion

        #region UserInfo Tests

        [TestMethod]
        public void UserInfo_Properties_SetCorrectly()
        {
            // Arrange
            var user = new UserInfo
            {
                Username = "JohnDoe",
                SampleCount = 76,
                ModelExists = true
            };

            // Assert
            Assert.AreEqual("JohnDoe", user.Username);
            Assert.AreEqual(76, user.SampleCount);
            Assert.IsTrue(user.ModelExists);
        }

        [TestMethod]
        public void UserInfo_DisplayName_ShowsCheckmarkWhenModelExists()
        {
            // Arrange
            var user = new UserInfo
            {
                Username = "TestUser",
                ModelExists = true
            };

            // Assert
            Assert.IsTrue(user.DisplayName.Contains("✓"));
            Assert.IsTrue(user.DisplayName.Contains("TestUser"));
        }

        [TestMethod]
        public void UserInfo_DisplayName_NoCheckmarkWhenNoModel()
        {
            // Arrange
            var user = new UserInfo
            {
                Username = "TestUser",
                ModelExists = false
            };

            // Assert
            Assert.AreEqual("TestUser", user.DisplayName);
            Assert.IsFalse(user.DisplayName.Contains("✓"));
        }

        #endregion

        #region GenerateResult Tests

        [TestMethod]
        public void GenerateResult_Success_PropertiesSetCorrectly()
        {
            // Arrange
            var result = new GenerateResult
            {
                Success = true,
                ImageBase64 = "dGVzdA==",
                Width = 200,
                Height = 100
            };

            // Assert
            Assert.IsTrue(result.Success);
            Assert.AreEqual("dGVzdA==", result.ImageBase64);
            Assert.AreEqual(200, result.Width);
            Assert.AreEqual(100, result.Height);
        }

        [TestMethod]
        public void GenerateResult_CreateError_ReturnsErrorResult()
        {
            // Act
            var result = GenerateResult.CreateError("Generation failed");

            // Assert
            Assert.IsFalse(result.Success);
            Assert.AreEqual("Generation failed", result.Error);
        }

        #endregion
    }
}
