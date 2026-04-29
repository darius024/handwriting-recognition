using System.Collections.Generic;

namespace Handwriting.Models
{
    #region Request Models

    /// <summary>
    /// Request data for uploading handwriting samples.
    /// </summary>
    public class UploadSamplesRequest
    {
        public string Username { get; set; }
        public Dictionary<string, string> Samples { get; set; }
    }

    /// <summary>
    /// Request data for starting model training.
    /// </summary>
    public class TrainModelRequest
    {
        public string Username { get; set; }
        public int SamplesPerChar { get; set; }
        public int Epochs { get; set; }
    }

    /// <summary>
    /// Request data for character/text prediction.
    /// </summary>
    public class PredictRequest
    {
        public string Username { get; set; }
        public string Image { get; set; }  // Base64 encoded
    }

    #endregion

    #region Response Models

    /// <summary>
    /// Generic API response wrapper.
    /// </summary>
    public class ApiResponse
    {
        public bool Success { get; set; }
        public string Message { get; set; }
        public string Error { get; set; }
        public Dictionary<string, object> Data { get; set; }

        public static ApiResponse CreateError(string message, string error = null)
        {
            return new ApiResponse
            {
                Success = false,
                Message = message,
                Error = error ?? message
            };
        }

        public static ApiResponse CreateSuccess(string message)
        {
            return new ApiResponse
            {
                Success = true,
                Message = message
            };
        }
    }

    /// <summary>
    /// Training status information.
    /// </summary>
    public class TrainingStatus
    {
        public string Username { get; set; }
        public string Status { get; set; }
        public int Progress { get; set; }
        public string Message { get; set; }
        public bool ModelExists { get; set; }

        /// <summary>
        /// Whether training is currently in progress.
        /// </summary>
        public bool IsTraining => 
            Status == "generating_dataset" || Status == "training";

        /// <summary>
        /// Whether training has completed successfully.
        /// </summary>
        public bool IsCompleted => 
            Status == "completed" || Status == "ready";

        /// <summary>
        /// Whether an error occurred.
        /// </summary>
        public bool HasError => 
            Status == "error";

        /// <summary>
        /// Whether training hasn't been started yet.
        /// </summary>
        public bool NotStarted => 
            Status == "not_started";

        public static TrainingStatus CreateError(string username, string message)
        {
            return new TrainingStatus
            {
                Username = username,
                Status = "error",
                Message = message
            };
        }
    }

    /// <summary>
    /// Single entry in the top-K prediction list returned by the backend.
    /// </summary>
    public class PredictionCandidate
    {
        public string Label { get; set; }
        public double Confidence { get; set; }
    }

    /// <summary>
    /// Single character prediction result.
    /// </summary>
    public class PredictionResult
    {
        public bool Success { get; set; }
        public string Prediction { get; set; }
        public double Confidence { get; set; }
        public string Error { get; set; }

        /// <summary>
        /// Top-5 candidates returned by the backend, ordered by confidence.
        /// May be empty when the backend response did not include them.
        /// </summary>
        public List<PredictionCandidate> Top5 { get; set; } = new List<PredictionCandidate>();

        public static PredictionResult CreateError(string error)
        {
            return new PredictionResult
            {
                Success = false,
                Error = error
            };
        }
    }

    /// <summary>
    /// Text prediction result (multiple characters).
    /// </summary>
    public class TextPredictionResult
    {
        public bool Success { get; set; }
        public string Text { get; set; }
        public int CharactersFound { get; set; }
        public string Error { get; set; }

        public static TextPredictionResult CreateError(string error)
        {
            return new TextPredictionResult
            {
                Success = false,
                Error = error
            };
        }
    }

    /// <summary>
    /// User profile information.
    /// </summary>
    public class UserInfo
    {
        public string Username { get; set; }
        public int SampleCount { get; set; }
        public bool ModelExists { get; set; }

        /// <summary>
        /// Display name showing model status.
        /// </summary>
        public string DisplayName => 
            ModelExists ? $"{Username} ✓" : Username;
    }

    /// <summary>
    /// Result from text-to-handwriting generation.
    /// </summary>
    public class GenerateResult
    {
        public bool Success { get; set; }
        public string ImageBase64 { get; set; }
        public int Width { get; set; }
        public int Height { get; set; }
        public string Error { get; set; }

        /// <summary>
        /// Characters the backend was actually able to render. Useful for
        /// surfacing "missing glyph" warnings to the user.
        /// </summary>
        public List<string> AvailableChars { get; set; } = new List<string>();

        public static GenerateResult CreateError(string error)
        {
            return new GenerateResult
            {
                Success = false,
                Error = error
            };
        }
    }

    #endregion
}
