import unittest
import tempfile
import json
import yaml
from pathlib import Path
from unittest.mock import patch, MagicMock

# Import fungsi dari mock_server
import sys
sys.path.append('.')
from mock_server import load_api_definition, validate_api_definition, create_mock_server


class TestLoadApiDefinition(unittest.TestCase):
    """Test class untuk fungsi load_api_definition"""
    
    def setUp(self):
        """Persiapan sebelum setiap test"""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Pembersihan setelah setiap test"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_load_json_file(self):
        """Test memuat file JSON"""
        # Buat file JSON sementara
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
        """Test memuat file YAML"""
        # Buat file YAML sementara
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
        """Test memuat file YML"""
        # Buat file YML sementara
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
        """Test ketika file tidak ditemukan"""
        fake_path = Path(self.temp_dir) / "nonexistent.json"
        
        with self.assertRaises(FileNotFoundError):
            load_api_definition(fake_path)
    
    def test_unsupported_format(self):
        """Test ketika format file tidak didukung"""
        txt_file = Path(self.temp_dir) / "test.txt"
        with open(txt_file, 'w') as f:
            f.write("test")
        
        with self.assertRaises(ValueError):
            load_api_definition(txt_file)


class TestValidateApiDefinition(unittest.TestCase):
    """Test class untuk fungsi validate_api_definition"""
    
    def test_valid_definition(self):
        """Test definisi API yang valid"""
        valid_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {}
                }
            ]
        }
        
        # Harus lolos tanpa exception
        validate_api_definition(valid_def)
    
    def test_missing_endpoints_key(self):
        """Test definisi tanpa kunci endpoints"""
        invalid_def = {
            "other_key": []
        }
        
        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)
    
    def test_endpoints_not_list(self):
        """Test ketika endpoints bukan berupa list"""
        invalid_def = {
            "endpoints": "not_a_list"
        }
        
        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)
    
    def test_endpoint_not_dict(self):
        """Test ketika endpoint bukan berupa dict"""
        invalid_def = {
            "endpoints": ["not_a_dict"]
        }
        
        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)
    
    def test_missing_path_in_endpoint(self):
        """Test endpoint tanpa kunci path"""
        invalid_def = {
            "endpoints": [
                {
                    "method": "GET",
                    "response": {}
                }
            ]
        }
        
        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)
    
    def test_missing_method_in_endpoint(self):
        """Test endpoint tanpa kunci method"""
        invalid_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "response": {}
                }
            ]
        }
        
        with self.assertRaises(ValueError):
            validate_api_definition(invalid_def)
    
    def test_valid_with_optional_fields(self):
        """Test definisi valid dengan field opsional"""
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
        
        # Harus lolos tanpa exception
        validate_api_definition(valid_def)


class TestCreateMockServer(unittest.TestCase):
    """Test class untuk fungsi create_mock_server"""
    
    def test_create_server_with_basic_definition(self):
        """Test pembuatan server dengan definisi dasar"""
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
        
        # Periksa apakah aplikasi FastAPI dibuat
        self.assertIsNotNone(app)
        
        # Periksa apakah route ditambahkan
        routes = [route.path for route in app.routes]
        self.assertIn("/test", routes)
    
    def test_create_server_with_multiple_endpoints(self):
        """Test pembuatan server dengan banyak endpoint"""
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
        
        # Periksa apakah semua route ditambahkan
        routes = [route.path for route in app.routes]
        self.assertIn("/users", routes)
        self.assertIn("/products", routes)
    
    def test_home_route_exists(self):
        """Test bahwa route home (/) selalu ada"""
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


class TestStatusCodeFeature(unittest.TestCase):
    """Test class untuk fitur status code kustom"""
    
    def test_default_status_code_200(self):
        """Test bahwa status code default adalah 200"""
        from fastapi.testclient import TestClient
        
        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                    # Tidak ada status_code, jadi harus default ke 200
                }
            ]
        }
        
        app = create_mock_server(api_def)
        client = TestClient(app)
        
        response = client.get("/test")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "success"})
    
    def test_custom_status_code_201(self):
        """Test status code kustom 201"""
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
        """Test status code kustom 404"""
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
        """Test status code kustom 500"""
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
    """Test class untuk fitur delay simulasi"""
    
    def test_no_delay_by_default(self):
        """Test bahwa tidak ada delay secara default"""
        from fastapi.testclient import TestClient
        import time
        
        api_def = {
            "endpoints": [
                {
                    "path": "/test",
                    "method": "GET",
                    "response": {"message": "success"}
                    # Tidak ada delay, jadi harus default ke 0
                }
            ]
        }
        
        app = create_mock_server(api_def)
        client = TestClient(app)
        
        start_time = time.time()
        response = client.get("/test")
        end_time = time.time()
        
        duration = end_time - start_time
        
        # Durasi harus kurang dari 0.1 detik karena tidak ada delay
        self.assertLess(duration, 0.1)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "success"})
    
    def test_custom_delay_0_5_seconds(self):
        """Test delay kustom 0.5 detik"""
        from fastapi.testclient import TestClient
        import time
        
        api_def = {
            "endpoints": [
                {
                    "path": "/delayed",
                    "method": "GET",
                    "response": {"message": "after delay"},
                    "delay": 0.5  # 0.5 detik delay
                }
            ]
        }
        
        app = create_mock_server(api_def)
        client = TestClient(app)
        
        start_time = time.time()
        response = client.get("/delayed")
        end_time = time.time()
        
        duration = end_time - start_time
        
        # Durasi harus sekitar 0.5 detik (dengan toleransi 0.1 detik)
        self.assertGreaterEqual(duration, 0.4)  # Sedikit kurang dari 0.5 karena overhead
        self.assertLess(duration, 0.7)  # Tapi tidak lebih dari 0.7 detik
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "after delay"})
    
    def test_custom_delay_1_second(self):
        """Test delay kustom 1 detik"""
        from fastapi.testclient import TestClient
        import time
        
        api_def = {
            "endpoints": [
                {
                    "path": "/delayed1s",
                    "method": "GET",
                    "response": {"message": "after 1s delay"},
                    "delay": 1.0  # 1 detik delay
                }
            ]
        }
        
        app = create_mock_server(api_def)
        client = TestClient(app)
        
        start_time = time.time()
        response = client.get("/delayed1s")
        end_time = time.time()
        
        duration = end_time - start_time
        
        # Durasi harus sekitar 1 detik (dengan toleransi 0.2 detik)
        self.assertGreaterEqual(duration, 0.8)  # Sedikit kurang dari 1 karena overhead
        self.assertLess(duration, 1.3)  # Tapi tidak lebih dari 1.3 detik
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "after 1s delay"})


class TestHttpMethods(unittest.TestCase):
    """Test class untuk metode HTTP yang didukung"""
    
    def test_get_method(self):
        """Test metode GET"""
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
        """Test metode POST"""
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
        """Test metode PUT"""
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
        """Test metode DELETE"""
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
        """Test metode PATCH"""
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
        """Test beberapa metode pada path yang sama"""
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
        
        # Test GET
        get_response = client.get("/resource")
        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.json(), {"method": "GET", "data": "retrieved"})
        
        # Test POST
        post_response = client.post("/resource")
        self.assertEqual(post_response.status_code, 200)
        self.assertEqual(post_response.json(), {"method": "POST", "data": "created"})
        
        # Test PUT
        put_response = client.put("/resource")
        self.assertEqual(put_response.status_code, 200)
        self.assertEqual(put_response.json(), {"method": "PUT", "data": "updated"})


if __name__ == '__main__':
    unittest.main()