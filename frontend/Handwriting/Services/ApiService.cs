using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Net.Http;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using Handwriting.Config;
using Handwriting.Models;

namespace Handwriting.Services
{
    /// <summary>
    /// Service for communicating with the Python ML backend API.
    ///
    /// Lifetime: this class is consumed as a process-wide singleton via
    /// <see cref="Instance"/>. <see cref="IDisposable"/> is implemented so
    /// the underlying <see cref="HttpClient"/> can be released
    /// deterministically in tests and on application shutdown, but in the
    /// regular application lifecycle the OS reclaims the socket pool when
    /// the process exits and <see cref="Dispose"/> does not need to be
    /// called explicitly.
    /// Thread-safe singleton access via <see cref="Instance"/>.
    /// </summary>
    public sealed class ApiService : IDisposable
    {
        #region Singleton Pattern

        private static readonly Lazy<ApiService> _instance = 
            new Lazy<ApiService>(() => new ApiService(), LazyThreadSafetyMode.ExecutionAndPublication);

        /// <summary>
        /// Gets the singleton instance of the API service.
        /// </summary>
        public static ApiService Instance => _instance.Value;

        #endregion

        #region Private Fields

        private readonly HttpClient _httpClient;
        private readonly string _baseUrl;
        private readonly JavaScriptSerializer _serializer;
        private bool _disposed;

        #endregion

        #region Constructor

        /// <summary>
        /// Private constructor - use Instance property instead.
        /// </summary>
        private ApiService()
        {
            _baseUrl = AppSettings.ApiBaseUrl.TrimEnd('/');
            _httpClient = new HttpClient
            {
                Timeout = AppSettings.ApiTimeout
            };
            _serializer = new JavaScriptSerializer
            {
                MaxJsonLength = int.MaxValue
            };
        }

        #endregion

        #region Sample Upload

        /// <summary>
        /// Upload handwriting samples to the backend.
        /// </summary>
        /// <param name="username">User profile name</param>
        /// <param name="samples">Dictionary of character label to bitmap image</param>
        /// <returns>Upload result</returns>
        public async Task<ApiResponse> UploadSamplesAsync(string username, Dictionary<string, Bitmap> samples)
        {
            ThrowIfDisposed();

            try
            {
                // Convert bitmaps to base64
                var base64Samples = new Dictionary<string, string>();
                foreach (var kvp in samples)
                {
                    base64Samples[kvp.Key] = BitmapToBase64(kvp.Value);
                }

                var requestData = new Dictionary<string, object>
                {
                    { "username", username },
                    { "samples", base64Samples }
                };

                return await PostJsonAsync<ApiResponse>("/api/samples/upload", requestData);
            }
            catch (Exception ex)
            {
                return ApiResponse.CreateError("Connection error", ex.Message);
            }
        }

        #endregion

        #region Training

        /// <summary>
        /// Start training for a user.
        /// </summary>
        /// <param name="username">User profile name</param>
        /// <param name="samplesPerChar">Number of augmented samples per character</param>
        /// <param name="epochs">Training epochs</param>
        /// <returns>Training start result</returns>
        public async Task<ApiResponse> StartTrainingAsync(
            string username, 
            int? samplesPerChar = null, 
            int? epochs = null)
        {
            ThrowIfDisposed();

            try
            {
                var requestData = new Dictionary<string, object>
                {
                    { "username", username },
                    { "samples_per_char", samplesPerChar ?? AppSettings.DefaultSamplesPerChar },
                    { "epochs", epochs ?? AppSettings.DefaultEpochs }
                };

                return await PostJsonAsync<ApiResponse>("/api/train", requestData);
            }
            catch (Exception ex)
            {
                return ApiResponse.CreateError("Connection error", ex.Message);
            }
        }

        /// <summary>
        /// Get training status for a user.
        /// </summary>
        /// <param name="username">User profile name</param>
        /// <returns>Training status</returns>
        public async Task<TrainingStatus> GetTrainingStatusAsync(string username)
        {
            ThrowIfDisposed();

            try
            {
                var response = await _httpClient.GetAsync($"{_baseUrl}/api/train/status/{Uri.EscapeDataString(username)}");
                string responseBody = await response.Content.ReadAsStringAsync();

                var result = _serializer.Deserialize<Dictionary<string, object>>(responseBody);

                return new TrainingStatus
                {
                    Username = username,
                    Status = GetStringValue(result, "status", "unknown"),
                    Progress = GetIntValue(result, "progress", 0),
                    Message = GetStringValue(result, "message", ""),
                    ModelExists = GetBoolValue(result, "model_exists", false)
                };
            }
            catch (Exception ex)
            {
                return TrainingStatus.CreateError(username, ex.Message);
            }
        }

        #endregion

        #region Prediction

        /// <summary>
        /// Predict a single character from an image.
        /// </summary>
        /// <param name="username">User profile name</param>
        /// <param name="image">Character image</param>
        /// <returns>Prediction result</returns>
        public async Task<PredictionResult> PredictCharacterAsync(string username, Bitmap image)
        {
            ThrowIfDisposed();

            try
            {
                var requestData = new Dictionary<string, object>
                {
                    { "username", username },
                    { "image", BitmapToBase64(image) }
                };

                string json = _serializer.Serialize(requestData);
                var content = new StringContent(json, Encoding.UTF8, "application/json");

                var response = await _httpClient.PostAsync($"{_baseUrl}/api/predict", content);
                string responseBody = await response.Content.ReadAsStringAsync();

                var result = _serializer.Deserialize<Dictionary<string, object>>(responseBody);

                if (response.IsSuccessStatusCode)
                {
                    return new PredictionResult
                    {
                        Success = true,
                        Prediction = GetStringValue(result, "prediction", ""),
                        Confidence = GetDoubleValue(result, "confidence", 0),
                        Top5 = GetTopKList(result, "top_5")
                    };
                }
                else
                {
                    return PredictionResult.CreateError(
                        GetStringValue(result, "error", "Prediction failed"));
                }
            }
            catch (Exception ex)
            {
                return PredictionResult.CreateError(ex.Message);
            }
        }

        /// <summary>
        /// Predict text from an image with multiple characters.
        /// </summary>
        /// <param name="username">User profile name</param>
        /// <param name="image">Image containing text</param>
        /// <returns>Text prediction result</returns>
        public async Task<TextPredictionResult> PredictTextAsync(string username, Bitmap image)
        {
            ThrowIfDisposed();

            try
            {
                var requestData = new Dictionary<string, object>
                {
                    { "username", username },
                    { "image", BitmapToBase64(image) }
                };

                string json = _serializer.Serialize(requestData);
                var content = new StringContent(json, Encoding.UTF8, "application/json");

                var response = await _httpClient.PostAsync($"{_baseUrl}/api/predict/text", content);
                string responseBody = await response.Content.ReadAsStringAsync();

                var result = _serializer.Deserialize<Dictionary<string, object>>(responseBody);

                if (response.IsSuccessStatusCode)
                {
                    return new TextPredictionResult
                    {
                        Success = true,
                        Text = GetStringValue(result, "text", ""),
                        CharactersFound = GetIntValue(result, "characters_found", 0)
                    };
                }
                else
                {
                    return TextPredictionResult.CreateError(
                        GetStringValue(result, "error", "Prediction failed"));
                }
            }
            catch (Exception ex)
            {
                return TextPredictionResult.CreateError(ex.Message);
            }
        }

        #endregion

        #region Text to Handwriting

        /// <summary>
        /// Generate handwritten image from text.
        /// </summary>
        /// <param name="username">User profile name</param>
        /// <param name="text">Text to convert to handwriting</param>
        /// <param name="charHeight">Character height in pixels</param>
        /// <param name="lineSpacing">Line spacing multiplier</param>
        /// <param name="variation">Natural variation amount (0-1)</param>
        /// <returns>Generated handwriting image result</returns>
        public async Task<GenerateResult> GenerateHandwritingAsync(
            string username,
            string text,
            int charHeight = 64,
            double lineSpacing = 1.5,
            double variation = 0.1)
        {
            ThrowIfDisposed();

            try
            {
                var requestData = new Dictionary<string, object>
                {
                    { "username", username },
                    { "text", text },
                    { "char_height", charHeight },
                    { "line_spacing", lineSpacing },
                    { "variation", variation }
                };

                string json = _serializer.Serialize(requestData);
                var content = new StringContent(json, Encoding.UTF8, "application/json");

                var response = await _httpClient.PostAsync($"{_baseUrl}/api/generate", content);
                string responseBody = await response.Content.ReadAsStringAsync();

                var result = _serializer.Deserialize<Dictionary<string, object>>(responseBody);

                if (response.IsSuccessStatusCode)
                {
                    return new GenerateResult
                    {
                        Success = true,
                        ImageBase64 = GetStringValue(result, "image", ""),
                        Width = GetIntValue(result, "width", 0),
                        Height = GetIntValue(result, "height", 0),
                        AvailableChars = GetStringList(result, "available_chars")
                    };
                }
                else
                {
                    return GenerateResult.CreateError(
                        GetStringValue(result, "error", "Generation failed"));
                }
            }
            catch (Exception ex)
            {
                return GenerateResult.CreateError(ex.Message);
            }
        }

        #endregion

        #region Users & Models

        /// <summary>
        /// Get list of users with samples.
        /// </summary>
        /// <returns>List of users</returns>
        public async Task<List<UserInfo>> GetUsersAsync()
        {
            ThrowIfDisposed();

            try
            {
                var response = await _httpClient.GetAsync($"{_baseUrl}/api/users");
                string responseBody = await response.Content.ReadAsStringAsync();

                var result = _serializer.Deserialize<Dictionary<string, object>>(responseBody);
                var users = new List<UserInfo>();

                if (result.ContainsKey("users"))
                {
                    var usersArray = result["users"] as object[];
                    if (usersArray != null)
                    {
                        foreach (var item in usersArray)
                        {
                            if (item is Dictionary<string, object> user)
                            {
                                users.Add(new UserInfo
                                {
                                    Username = GetStringValue(user, "username", ""),
                                    SampleCount = GetIntValue(user, "sample_count", 0),
                                    ModelExists = GetBoolValue(user, "model_exists", false)
                                });
                            }
                        }
                    }
                }

                return users;
            }
            catch
            {
                return new List<UserInfo>();
            }
        }

        /// <summary>
        /// Check if the API server is running.
        /// </summary>
        /// <returns>True if server is healthy</returns>
        public async Task<bool> CheckHealthAsync()
        {
            ThrowIfDisposed();

            try
            {
                var cts = new CancellationTokenSource(TimeSpan.FromSeconds(5));
                var response = await _httpClient.GetAsync($"{_baseUrl}/api/health", cts.Token);
                return response.IsSuccessStatusCode;
            }
            catch
            {
                return false;
            }
        }

        #endregion

        #region Private Helpers

        private async Task<T> PostJsonAsync<T>(string endpoint, object data) where T : ApiResponse, new()
        {
            string json = _serializer.Serialize(data);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync($"{_baseUrl}{endpoint}", content);
            string responseBody = await response.Content.ReadAsStringAsync();

            var result = _serializer.Deserialize<Dictionary<string, object>>(responseBody);

            if (response.IsSuccessStatusCode)
            {
                return new T
                {
                    Success = true,
                    Message = GetStringValue(result, "message", "Success"),
                    Data = result
                };
            }
            else
            {
                return new T
                {
                    Success = false,
                    Message = $"Request failed: {response.StatusCode}",
                    Error = GetStringValue(result, "error", responseBody)
                };
            }
        }

        private static string BitmapToBase64(Bitmap bitmap)
        {
            using (var ms = new MemoryStream())
            {
                bitmap.Save(ms, ImageFormat.Png);
                byte[] imageBytes = ms.ToArray();
                return Convert.ToBase64String(imageBytes);
            }
        }

        private static string GetStringValue(Dictionary<string, object> dict, string key, string defaultValue)
        {
            if (dict != null && dict.TryGetValue(key, out var value) && value != null)
            {
                return value.ToString();
            }
            return defaultValue;
        }

        private static int GetIntValue(Dictionary<string, object> dict, string key, int defaultValue)
        {
            if (dict != null && dict.TryGetValue(key, out var value) && value != null)
            {
                if (value is int intVal) return intVal;
                if (int.TryParse(value.ToString(), out int parsed)) return parsed;
            }
            return defaultValue;
        }

        private static double GetDoubleValue(Dictionary<string, object> dict, string key, double defaultValue)
        {
            if (dict != null && dict.TryGetValue(key, out var value) && value != null)
            {
                if (value is double dblVal) return dblVal;
                if (double.TryParse(value.ToString(), out double parsed)) return parsed;
            }
            return defaultValue;
        }

        private static bool GetBoolValue(Dictionary<string, object> dict, string key, bool defaultValue)
        {
            if (dict != null && dict.TryGetValue(key, out var value) && value != null)
            {
                if (value is bool boolVal) return boolVal;
                if (bool.TryParse(value.ToString(), out bool parsed)) return parsed;
            }
            return defaultValue;
        }

        /// <summary>
        /// Pull a list of strings out of a deserialized JSON object. Returns
        /// an empty list (never null) when the key is absent or the value is
        /// not an array.
        /// </summary>
        private static List<string> GetStringList(Dictionary<string, object> dict, string key)
        {
            var list = new List<string>();
            if (dict == null || !dict.TryGetValue(key, out var value) || value == null)
            {
                return list;
            }
            if (value is object[] array)
            {
                foreach (var item in array)
                {
                    if (item != null) list.Add(item.ToString());
                }
            }
            return list;
        }

        /// <summary>
        /// Decode a top-K candidates list. The backend returns each entry as
        /// ``{"label": str, "confidence": float}``.
        /// </summary>
        private static List<PredictionCandidate> GetTopKList(
            Dictionary<string, object> dict, string key)
        {
            var list = new List<PredictionCandidate>();
            if (dict == null || !dict.TryGetValue(key, out var value) || value == null)
            {
                return list;
            }
            if (value is object[] array)
            {
                foreach (var item in array)
                {
                    if (item is Dictionary<string, object> candidate)
                    {
                        list.Add(new PredictionCandidate
                        {
                            Label = GetStringValue(candidate, "label", ""),
                            Confidence = GetDoubleValue(candidate, "confidence", 0.0)
                        });
                    }
                }
            }
            return list;
        }

        private void ThrowIfDisposed()
        {
            if (_disposed)
            {
                throw new ObjectDisposedException(nameof(ApiService));
            }
        }

        #endregion

        #region IDisposable

        /// <summary>
        /// Dispose of the HttpClient resources.
        /// </summary>
        public void Dispose()
        {
            if (!_disposed)
            {
                _httpClient?.Dispose();
                _disposed = true;
            }
        }

        #endregion
    }
}
