# Mock API Server CLI

A tool for reading JSON/YAML files containing API endpoint definitions and running a local server that provides endpoints according to the given definitions.

## Features

- Supports GET, POST, PUT, DELETE, and PATCH methods
- Customizable HTTP status codes
- Delay simulation to mimic real API response times
- Support for JSON and YAML formats
- Simple CLI interface

## Installation

Make sure you have Python 3.7+ installed on your system. Then install the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the mock API server with the command:

```bash
python mock_server.py <definition_file> [options]
```

### Options

- `--port` or `-p`: Server port (default: 8000)
- `--host` or `-H`: Server host (default: 127.0.0.1)

Examples:

```bash
python mock_server.py example_api.json
python mock_server.py example_api.yaml --port 3000
python mock_server.py example_api.json --host 0.0.0.0 --port 5000
```

## API Definition Format

API definition files can be in JSON or YAML format. Basic structure:

```json
{
  "endpoints": [
    {
      "path": "/users",
      "method": "GET",
      "response": {
        "data": []
      },
      "status_code": 200,
      "delay": 0.5
    }
  ]
}
```

### Endpoint Properties

- `path`: Endpoint path (e.g., `/users`, `/users/{id}`)
- `method`: HTTP method (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`)
- `response`: Response data to be returned
- `status_code`: HTTP status code (default: 200)
- `delay`: Delay time in seconds before returning the response (default: 0)

## Examples

See the `example_api.json` and `example_api.yaml` files for example API definitions that can be used.

## Testing

This project is equipped with comprehensive unit tests to ensure all functions are working properly:

```bash
pip install pytest httpx
python -m pytest test_mock_server.py -v
```

## License

Apache-2.0

## Contributing

Please create a pull request if you want to add features or fix bugs.