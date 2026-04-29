using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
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

        #region Events

        /// <summary>
        /// Raised when a user logs in. The argument is the freshly logged-in
        /// username.
        /// </summary>
        public static event EventHandler<string> LoggedIn;

        /// <summary>
        /// Raised when the current user logs out. The argument is the
        /// username that was logged in just before the logout, or ``null``
        /// when no user was logged in.
        /// </summary>
        public static event EventHandler<string> LoggedOut;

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

            LoggedIn?.Invoke(null, _currentUsername);
            return true;
        }

        /// <summary>
        /// Log out the current user.
        /// </summary>
        public static void Logout()
        {
            string previous = _currentUsername;
            _currentUsername = null;
            _isLoggedIn = false;
            LoggedOut?.Invoke(null, previous);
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
        /// Gets all existing local profiles (directories with samples),
        /// sorted alphabetically. Returned as a read-only list so callers
        /// cannot accidentally mutate the snapshot.
        /// </summary>
        public static IReadOnlyList<string> GetLocalProfiles()
        {
            string samplesRoot = Path.Combine(Application.StartupPath, "Samples");

            if (!Directory.Exists(samplesRoot))
            {
                return Array.Empty<string>();
            }

            return Directory
                .GetDirectories(samplesRoot)
                .Select(Path.GetFileName)
                .OrderBy(name => name, StringComparer.OrdinalIgnoreCase)
                .ToList()
                .AsReadOnly();
        }

        #endregion
    }
}
