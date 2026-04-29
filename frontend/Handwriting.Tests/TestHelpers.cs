using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;

namespace Handwriting.Tests
{
    /// <summary>
    /// Helper methods for unit tests.
    /// </summary>
    public static class TestHelpers
    {
        /// <summary>
        /// Creates a test bitmap with a simple character drawn on it.
        /// </summary>
        /// <param name="width">Image width</param>
        /// <param name="height">Image height</param>
        /// <param name="character">Character to draw</param>
        /// <returns>Bitmap with character</returns>
        public static Bitmap CreateTestBitmap(int width = 64, int height = 64, char character = 'A')
        {
            var bitmap = new Bitmap(width, height);
            
            using (var graphics = Graphics.FromImage(bitmap))
            {
                // White background
                graphics.Clear(Color.White);
                
                // Draw character in black
                using (var font = new Font("Arial", 40, FontStyle.Bold))
                using (var brush = new SolidBrush(Color.Black))
                {
                    var textSize = graphics.MeasureString(character.ToString(), font);
                    float x = (width - textSize.Width) / 2;
                    float y = (height - textSize.Height) / 2;
                    graphics.DrawString(character.ToString(), font, brush, x, y);
                }
            }
            
            return bitmap;
        }

        /// <summary>
        /// Creates a blank white bitmap.
        /// </summary>
        /// <param name="width">Image width</param>
        /// <param name="height">Image height</param>
        /// <returns>Blank white bitmap</returns>
        public static Bitmap CreateBlankBitmap(int width = 64, int height = 64)
        {
            var bitmap = new Bitmap(width, height);
            
            using (var graphics = Graphics.FromImage(bitmap))
            {
                graphics.Clear(Color.White);
            }
            
            return bitmap;
        }

        /// <summary>
        /// Converts a bitmap to base64 string.
        /// </summary>
        /// <param name="bitmap">Source bitmap</param>
        /// <param name="format">Image format</param>
        /// <returns>Base64 encoded string</returns>
        public static string BitmapToBase64(Bitmap bitmap, ImageFormat format = null)
        {
            format = format ?? ImageFormat.Png;
            
            using (var memoryStream = new MemoryStream())
            {
                bitmap.Save(memoryStream, format);
                return Convert.ToBase64String(memoryStream.ToArray());
            }
        }

        /// <summary>
        /// Converts a base64 string to bitmap.
        /// </summary>
        /// <param name="base64">Base64 encoded image</param>
        /// <returns>Decoded bitmap</returns>
        public static Bitmap Base64ToBitmap(string base64)
        {
            byte[] imageBytes = Convert.FromBase64String(base64);

            // ``Bitmap`` retains a reference to the underlying stream for the
            // lifetime of the image, so we copy the decoded bitmap and let
            // the stream/temporary bitmap be disposed by the ``using`` blocks.
            using (var memoryStream = new MemoryStream(imageBytes))
            using (var loaded = new Bitmap(memoryStream))
            {
                return new Bitmap(loaded);
            }
        }

        /// <summary>
        /// Creates a temporary directory for test files.
        /// </summary>
        /// <returns>Path to temporary directory</returns>
        public static string CreateTempDirectory()
        {
            string tempPath = Path.Combine(Path.GetTempPath(), "HandwritingTests", Guid.NewGuid().ToString());
            Directory.CreateDirectory(tempPath);
            return tempPath;
        }

        /// <summary>
        /// Cleans up a temporary directory.
        /// </summary>
        /// <param name="path">Directory path to remove</param>
        public static void CleanupTempDirectory(string path)
        {
            if (Directory.Exists(path))
            {
                try
                {
                    Directory.Delete(path, recursive: true);
                }
                catch
                {
                    // Ignore cleanup errors
                }
            }
        }

        /// <summary>
        /// Generates a random username for testing.
        /// </summary>
        /// <returns>Random username</returns>
        public static string GenerateRandomUsername()
        {
            return $"TestUser_{Guid.NewGuid().ToString("N").Substring(0, 8)}";
        }
    }
}
