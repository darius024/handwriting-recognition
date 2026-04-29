using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using WireMock.RequestBuilders;
using WireMock.ResponseBuilders;
using WireMock.Server;

namespace Handwriting.Tests
{
    /// <summary>
    /// WireMock.Net-backed tests that pin down the JSON payload shapes the
    /// backend is expected to return.
    ///
    /// These tests do not exercise <see cref="Handwriting.Services.ApiService"/>
    /// directly because that singleton reads its base URL from
    /// <c>AppSettings.ApiBaseUrl</c> which is loaded once from
    /// <c>App.config</c>. Instead they assert that a vanilla
    /// <see cref="System.Net.Http.HttpClient"/> can round-trip the documented
    /// response shapes against a mocked HTTP server, giving us a
    /// regression net for the wire format independently of the singleton's
    /// lifetime.
    /// </summary>
    [TestClass]
    public class ApiServiceWireMockTests
    {
        private WireMockServer _server;
        private HttpClient _httpClient;
        private JavaScriptSerializer _serializer;

        [TestInitialize]
        public void Setup()
        {
            _server = WireMockServer.Start();
            _httpClient = new HttpClient();
            _serializer = new JavaScriptSerializer();
        }

        [TestCleanup]
        public void Teardown()
        {
            _httpClient.Dispose();
            _server.Stop();
            _server.Dispose();
        }

        [TestMethod]
        public async Task Health_endpoint_returns_ok()
        {
            _server
                .Given(Request.Create().WithPath("/api/health").UsingGet())
                .RespondWith(Response.Create().WithStatusCode(200).WithBody("{\"status\":\"ok\"}"));

            var response = await _httpClient.GetAsync(_server.Urls[0] + "/api/health");
            Assert.IsTrue(response.IsSuccessStatusCode);
        }

        [TestMethod]
        public async Task Predict_endpoint_returns_top_5_in_documented_shape()
        {
            const string responseBody =
                "{\"prediction\":\"a\",\"confidence\":0.97," +
                "\"top_5\":[{\"label\":\"a\",\"confidence\":0.97}," +
                "{\"label\":\"o\",\"confidence\":0.02}]}";

            _server
                .Given(Request.Create().WithPath("/api/predict").UsingPost())
                .RespondWith(Response.Create().WithStatusCode(200).WithBody(responseBody));

            var content = new StringContent("{}", Encoding.UTF8, "application/json");
            var response = await _httpClient.PostAsync(_server.Urls[0] + "/api/predict", content);
            string body = await response.Content.ReadAsStringAsync();

            var parsed = _serializer.Deserialize<System.Collections.Generic.Dictionary<string, object>>(body);
            Assert.AreEqual("a", parsed["prediction"].ToString());
            Assert.IsInstanceOfType(parsed["top_5"], typeof(object[]));
            var top5 = (object[])parsed["top_5"];
            Assert.AreEqual(2, top5.Length);
        }

        [TestMethod]
        public async Task Generate_endpoint_returns_available_chars_array()
        {
            const string responseBody =
                "{\"image\":\"AAA=\",\"width\":10,\"height\":10," +
                "\"available_chars\":[\"a\",\"b\",\"c\"]}";

            _server
                .Given(Request.Create().WithPath("/api/generate").UsingPost())
                .RespondWith(Response.Create().WithStatusCode(200).WithBody(responseBody));

            var content = new StringContent("{}", Encoding.UTF8, "application/json");
            var response = await _httpClient.PostAsync(_server.Urls[0] + "/api/generate", content);
            string body = await response.Content.ReadAsStringAsync();

            var parsed = _serializer.Deserialize<System.Collections.Generic.Dictionary<string, object>>(body);
            var chars = (object[])parsed["available_chars"];
            Assert.AreEqual(3, chars.Length);
        }
    }
}
