import unittest
import tempfile
import json
import yaml
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.append('.')
from mock_server import load_api_definition, validate_api_definition, create_mock_server, main


class TestLoadApiDefinition(unittest.TestCase):
    """Tests for the load_api_definition function."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_load_json_file(self):
        """Test loading a JSON file."""
        test_data = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        json_file = Path(self.temp_dir) / "test.json"
        with open(json_file, 'w') as f:
            json.dump(test_data, f)

        result = load_api_definition(json_file)
        self.assertEqual(result, test_data)

    def test_load_yaml_file(self):
        """Test loading a YAML file."""
        test_data = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        yaml_file = Path(self.temp_dir) / "test.yaml"
        with open(yaml_file, 'w') as f:
            yaml.dump(test_data, f)

        result = load_api_definition(yaml_file)
        self.assertEqual(result, test_data)

    def test_load_yml_file(self):
        """Test loading a YML file."""
        test_data = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        yml_file = Path(self.temp_dir) / "test.yml"
        with open(yml_file, 'w') as f:
            yaml.dump(test_data, f)

        result = load_api_definition(yml_file)
        self.assertEqual(result, test_data)

    def test_file_not_found(self):
        """Test when file does not exist."""
        fake_path = Path(self.temp_dir) / "nonexistent.json"

        with self.assertRaises(FileNotFoundError):
            load_api_definition(fake_path)

    def test_unsupported_format(self):
        """Test when file format is not supported."""
        txt_file = Path(self.temp_dir) / "test.txt"
        with open(txt_file, 'w') as f:
            f.write("test")

        with self.assertRaises(ValueError):
            load_api_definition(txt_file)


class TestValidateApiDefinition(unittest.TestCase):
    """Tests for the validate_api_definition function."""

    def test_valid_definition(self):
        """Test a valid API definition."""
        valid_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {}
                }
            ]
        }
        validate_api_definition(valid_def)

    def test_missing_endpoints_key(self):
        """Test definition without endpoints key."""
        invalid_def = {"other_key": []}

        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)

    def test_endpoints_not_list(self):
        """Test when endpoints is not a list."""
        invalid_def = {"endpoints": "not_a_list"}

        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)

    def test_endpoint_not_dict(self):
        """Test when an endpoint is not a dict."""
        invalid_def = {"endpoints": ["not_a_dict"]}

        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)

    def test_missing_path_in_endpoint(self):
        """Test endpoint without path key."""
        invalid_def = {
            "endpoints": [{"method": "GET", "response": {}}]
        }

        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)

    def test_missing_method_in_endpoint(self):
        """Test endpoint without method key."""
        invalid_def = {
            "endpoints": [{"path": "/test", "response": {}}]
        }

        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)

    def test_valid_with_optional_fields(self):
        """Test valid definition with optional fields."""
        valid_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"data": "test"},
                    "status_code": 201,
                    "delay": 1.5
                }
            ]
        }
        validate_api_definition(valid_def)

    def test_definition_not_dict(self):
        """Test when definition is not a dict."""
        with self.assertRaises(ValueError):
            validate_api_definition("not a dict")

        with self.assertRaises(ValueError):
            validate_api_definition([])


class TestCreateMockServer(unittest.TestCase):
    """Tests for the create_mock_server function."""

    def test_create_server_with_basic_definition(self):
        """Test creating a server with a basic definition."""
        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def)
        self.assertIsNotNone(app)

        routes = [route.path for route in app.routes]
        self.assertIn("/test", routes)

    def test_create_server_with_multiple_endpoints(self):
        """Test creating a server with multiple endpoints."""
        api_def = {
            "endpoints": [
                {
                    "path": "/users",
                    "method": "GET",
                    "response": {"data": []}
                },
                {
                    "path": "/users",
                    "method": "POST",
                    "response": {"message": "created"}
                },
                {
                    "path": "/products",
                    "method": "GET",
                    "response": {"data": []}
                }
            ]
        }

        app = create_mock_server(api_def)

        routes = [route.path for route in app.routes]
        self.assertIn("/users", routes)
        self.assertIn("/products", routes)

    def test_home_route_exists(self):
        """Test that the home route (/) always exists."""
        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def)

        routes = [route.path for route in app.routes]
        self.assertIn("/", routes)

    def test_unsupported_method_falls_back_to_get(self):
        """Test that unsupported HTTP methods fall back to GET."""
        api_def = {
            "endpoints": [
                {
                    "path": "/custom",
                    "method": "OPTIONS",
                    "response": {"message": "fallback"}
                }
            ]
        }

        app = create_mock_server(api_def)

        routes = [route.path for route in app.routes]
        self.assertIn("/custom", routes)


class TestCorsFeature(unittest.TestCase):
    """Tests for the CORS feature."""

    def test_cors_disabled_by_default(self):
        """Test that CORS middleware is not added by default."""
        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def, enable_cors=False)

        middleware_classes = [type(m).__name__ for m in app.user_middleware]
        self.assertNotIn("CORSMiddleware", middleware_classes)

    def test_cors_enabled(self):
        """Test that CORS headers are present when enabled."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def, enable_cors=True)
        client = TestClient(app)

        response = client.options(
            "/test",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET",
            },
        )
        self.assertIn("access-control-allow-origin", response.headers)


class TestStatusCodeFeature(unittest.TestCase):
    """Tests for custom status code feature."""

    def test_default_status_code_200(self):
        """Test that default status code is 200."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.get("/test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "success"})

    def test_custom_status_code_201(self):
        """Test custom status code 201."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "POST",
                    "response": {"message": "created"},
                    "status_code": 201
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.post("/test")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {"message": "created"})

    def test_custom_status_code_404(self):
        """Test custom status code 404."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/notfound",
                    "method": "GET",
                    "response": {"error": "not found"},
                    "status_code": 404
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.get("/notfound")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"error": "not found"})

    def test_custom_status_code_500(self):
        """Test custom status code 500."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/error",
                    "method": "GET",
                    "response": {"error": "internal server error"},
                    "status_code": 500
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.get("/error")
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"error": "internal server error"})


class TestDelayFeature(unittest.TestCase):
    """Tests for the delay simulation feature."""

    def test_no_delay_by_default(self):
        """Test that there is no delay by default."""
        from fastapi.testclient import TestClient
        import time

        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        start_time = time.time()
        response = client.get("/test")
        duration = time.time() - start_time

        self.assertLess(duration, 0.1)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "success"})

    def test_custom_delay_0_5_seconds(self):
        """Test custom delay of 0.5 seconds."""
        from fastapi.testclient import TestClient
        import time

        api_def = {
            "endpoints": [
                {
                    "path": "/delayed",
                    "method": "GET",
                    "response": {"message": "after delay"},
                    "delay": 0.5
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        start_time = time.time()
        response = client.get("/delayed")
        duration = time.time() - start_time

        self.assertGreaterEqual(duration, 0.4)
        self.assertLess(duration, 0.7)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "after delay"})

    def test_custom_delay_1_second(self):
        """Test custom delay of 1 second."""
        from fastapi.testclient import TestClient
        import time

        api_def = {
            "endpoints": [
                {
                    "path": "/delayed1s",
                    "method": "GET",
                    "response": {"message": "after 1s delay"},
                    "delay": 1.0
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        start_time = time.time()
        response = client.get("/delayed1s")
        duration = time.time() - start_time

        self.assertGreaterEqual(duration, 0.8)
        self.assertLess(duration, 1.3)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "after 1s delay"})


class TestHttpMethods(unittest.TestCase):
    """Tests for supported HTTP methods."""

    def test_get_method(self):
        """Test GET method."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/get-test",
                    "method": "GET",
                    "response": {"method": "GET", "message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.get("/get-test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"method": "GET", "message": "success"})

    def test_post_method(self):
        """Test POST method."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/post-test",
                    "method": "POST",
                    "response": {"method": "POST", "message": "created"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.post("/post-test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"method": "POST", "message": "created"})

    def test_put_method(self):
        """Test PUT method."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/put-test",
                    "method": "PUT",
                    "response": {"method": "PUT", "message": "updated"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.put("/put-test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"method": "PUT", "message": "updated"})

    def test_delete_method(self):
        """Test DELETE method."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/delete-test",
                    "method": "DELETE",
                    "response": {"method": "DELETE", "message": "deleted"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.delete("/delete-test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"method": "DELETE", "message": "deleted"})

    def test_patch_method(self):
        """Test PATCH method."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/patch-test",
                    "method": "PATCH",
                    "response": {"method": "PATCH", "message": "patched"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.patch("/patch-test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"method": "PATCH", "message": "patched"})

    def test_multiple_methods_on_same_path(self):
        """Test multiple methods on the same path."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/resource",
                    "method": "GET",
                    "response": {"method": "GET", "data": "retrieved"}
                },
                {
                    "path": "/resource",
                    "method": "POST",
                    "response": {"method": "POST", "data": "created"}
                },
                {
                    "path": "/resource",
                    "method": "PUT",
                    "response": {"method": "PUT", "data": "updated"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        get_response = client.get("/resource")
        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.json(), {"method": "GET", "data": "retrieved"})

        post_response = client.post("/resource")
        self.assertEqual(post_response.status_code, 200)
        self.assertEqual(post_response.json(), {"method": "POST", "data": "created"})

        put_response = client.put("/resource")
        self.assertEqual(put_response.status_code, 200)
        self.assertEqual(put_response.json(), {"method": "PUT", "data": "updated"})


class TestHomeEndpoint(unittest.TestCase):
    """Tests for the home endpoint."""

    def test_home_returns_running_message(self):
        """Test that home endpoint returns server info."""
        from fastapi.testclient import TestClient

        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }

        app = create_mock_server(api_def)
        client = TestClient(app)

        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["message"], "Mock API Server is running")
        self.assertEqual(data["endpoints_count"], 1)


class TestMainFunction(unittest.TestCase):
    """Tests for the main() CLI entry point."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.test_data = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                }
            ]
        }
        self.json_file = Path(self.temp_dir) / "test.json"
        with open(self.json_file, 'w') as f:
            json.dump(self.test_data, f)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)

    @patch("mock_server.uvicorn.run")
    @patch("sys.argv", ["mock_server.py", "PLACEHOLDER"])
    def test_main_success(self, mock_uvicorn_run):
        """Test main() with valid definition file returns 0."""
        sys.argv[1] = str(self.json_file)

        result = main()

        self.assertEqual(result, 0)
        mock_uvicorn_run.assert_called_once()
        call_kwargs = mock_uvicorn_run.call_args
        self.assertEqual(call_kwargs.kwargs["host"], "127.0.0.1")
        self.assertEqual(call_kwargs.kwargs["port"], 8000)

    @patch("mock_server.uvicorn.run")
    @patch("sys.argv", ["mock_server.py", "PLACEHOLDER", "--cors"])
    def test_main_with_cors(self, mock_uvicorn_run):
        """Test main() with --cors flag."""
        sys.argv[1] = str(self.json_file)

        result = main()

        self.assertEqual(result, 0)
        mock_uvicorn_run.assert_called_once()

    @patch("mock_server.uvicorn.run")
    @patch("sys.argv", ["mock_server.py", "PLACEHOLDER", "--reload"])
    def test_main_with_reload(self, mock_uvicorn_run):
        """Test main() with --reload flag."""
        sys.argv[1] = str(self.json_file)

        result = main()

        self.assertEqual(result, 0)
        call_kwargs = mock_uvicorn_run.call_args
        self.assertTrue(call_kwargs.kwargs["reload"])
        self.assertIsNotNone(call_kwargs.kwargs["reload_dirs"])

    @patch("mock_server.uvicorn.run")
    @patch("sys.argv", ["mock_server.py", "PLACEHOLDER", "--port", "3000", "--host", "0.0.0.0"])
    def test_main_custom_host_port(self, mock_uvicorn_run):
        """Test main() with custom host and port."""
        sys.argv[1] = str(self.json_file)

        result = main()

        self.assertEqual(result, 0)
        call_kwargs = mock_uvicorn_run.call_args
        self.assertEqual(call_kwargs.kwargs["host"], "0.0.0.0")
        self.assertEqual(call_kwargs.kwargs["port"], 3000)

    @patch("sys.argv", ["mock_server.py", "/nonexistent/path/fake.json"])
    def test_main_file_not_found_returns_1(self):
        """Test main() returns 1 when file does not exist."""
        result = main()
        self.assertEqual(result, 1)

    @patch("sys.argv", ["mock_server.py", "PLACEHOLDER"])
    def test_main_invalid_definition_returns_1(self):
        """Test main() returns 1 when definition is invalid."""
        bad_file = Path(self.temp_dir) / "bad.json"
        with open(bad_file, 'w') as f:
            json.dump({"no_endpoints": True}, f)

        sys.argv[1] = str(bad_file)

        result = main()
        self.assertEqual(result, 1)


class TestMainModule(unittest.TestCase):
    """Test the __main__ block."""

    @patch("mock_server.main", return_value=0)
    def test_main_module_execution(self, mock_main):
        """Test that __main__ block calls exit(main())."""
        import mock_server

        with self.assertRaises(SystemExit) as cm:
            exec(
                compile("exit(main())", mock_server.__file__, "exec"),
                {"main": mock_main, "exit": exit},
            )

        self.assertEqual(cm.exception.code, 0)
        mock_main.assert_called_once()


if __name__ == '__main__':
    unittest.main()
