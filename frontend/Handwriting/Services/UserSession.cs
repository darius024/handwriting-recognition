using System;
using System.IO;
using System.Windows.Forms;

namespace Handwriting.Services
{
    /// <summary>
    /// Manages the current user session throughout the application.
    /// Provides centralized access to the logged-in user's information.
    /// </summary>
    public static class UserSession
    {
        #region Private Fields

        private static string _currentUsername;
        private static bool _isLoggedIn;

        #endregion

        #region Properties

        /// <summary>
        /// Gets the current logged-in username.
        /// </summary>
        public static string CurrentUsername => _currentUsername;

        /// <summary>
        /// Gets whether a user is currently logged in.
        /// </summary>
        public static bool IsLoggedIn => _isLoggedIn && !string.IsNullOrEmpty(_currentUsername);

        /// <summary>
        /// Gets the local samples directory for the current user.
        /// </summary>
        public static string UserSamplesDirectory
        {
            get
            {
                if (!IsLoggedIn) return null;
                return Path.Combine(Application.StartupPath, "Samples", _currentUsername);
            }
        }

        /// <summary>
        /// Gets whether the current user has local samples saved.
        /// </summary>
        public static bool HasLocalSamples
        {
            get
            {
                if (!IsLoggedIn) return false;
                string dir = UserSamplesDirectory;
                return Directory.Exists(dir) && Directory.GetFiles(dir, "*.png").Length > 0;
            }
        }

        #endregion

        #region Public Methods

        /// <summary>
        /// Log in a user by username.
        /// </summary>
        /// <param name="username">The username to log in</param>
        /// <returns>True if login was successful</returns>
        public static bool Login(string username)
        {
            if (string.IsNullOrWhiteSpace(username))
            {
                return false;
            }

            _currentUsername = username.Trim();
            _isLoggedIn = true;

            // Ensure the user's local directory exists
            EnsureUserDirectoryExists();

            return true;
        }

        /// <summary>
        /// Log out the current user.
        /// </summary>
        public static void Logout()
        {
            _currentUsername = null;
            _isLoggedIn = false;
        }

        /// <summary>
        /// Ensures the current user's samples directory exists.
        /// </summary>
        public static void EnsureUserDirectoryExists()
        {
            if (IsLoggedIn)
            {
                string dir = UserSamplesDirectory;
                if (!Directory.Exists(dir))
                {
                    Directory.CreateDirectory(dir);
                }
            }
        }

        /// <summary>
        /// Gets the path for a specific character sample for the current user.
        /// </summary>
        /// <param name="label">Character label</param>
        /// <returns>Full path to the sample file</returns>
        public static string GetSamplePath(string label)
        {
            if (!IsLoggedIn) return null;
            return Path.Combine(UserSamplesDirectory, $"{label}.png");
        }

        /// <summary>
        /// Gets all existing local profiles (directories with samples).
        /// </summary>
        /// <returns>Array of profile names</returns>
        public static string[] GetLocalProfiles()
        {
            string samplesRoot = Path.Combine(Application.StartupPath, "Samples");
            
            if (!Directory.Exists(samplesRoot))
            {
                return new string[0];
            }

            var directories = Directory.GetDirectories(samplesRoot);
            var profiles = new string[directories.Length];
            
            for (int i = 0; i < directories.Length; i++)
            {
                profiles[i] = Path.GetFileName(directories[i]);
            }

            return profiles;
        }

        #endregion
    }
}
