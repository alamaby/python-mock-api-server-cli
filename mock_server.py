#!/usr/bin/env python3
"""
Mock API Server CLI

A tool for reading JSON/YAML files containing API endpoint definitions
and running a local server that provides endpoints according to the given definitions.
"""

import argparse
import json
import logging
import asyncio
from pathlib import Path

import yaml
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn


logger = logging.getLogger("mock-server")

SUPPORTED_METHODS = {"GET", "POST", "PUT", "DELETE", "PATCH"}


def load_api_definition(file_path):
    """Load API definition from a JSON or YAML file."""
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        if file_path.suffix.lower() in [".yaml", ".yml"]:
            return yaml.safe_load(f)
        elif file_path.suffix.lower() == ".json":
            return json.load(f)
        else:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")


def validate_api_definition(definition):
    """Validate the structure of an API definition."""
    if not isinstance(definition, dict):
        raise ValueError("API definition must be a JSON/YAML object")

    if "endpoints" not in definition:
        raise ValueError("API definition must have an 'endpoints' property")

    if not isinstance(definition["endpoints"], list):
        raise ValueError("'endpoints' property must be an array")

    for i, endpoint in enumerate(definition["endpoints"]):
        if not isinstance(endpoint, dict):
            raise ValueError(f"Endpoint {i} must be an object")

        if "path" not in endpoint:
            raise ValueError(f"Endpoint {i} must have a 'path' property")

        if "method" not in endpoint:
            raise ValueError(f"Endpoint {i} must have a 'method' property")


def create_mock_server(api_definition, enable_cors=False):
    """Create a FastAPI server with endpoints based on the definition."""
    app = FastAPI(
        title="Mock API Server",
        description="Mock API server generated from a JSON/YAML definition",
        version="1.0.0",
    )

    if enable_cors:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @app.get("/")
    def home():
        return {
            "message": "Mock API Server is running",
            "endpoints_count": len(api_definition["endpoints"]),
        }

    for endpoint_def in api_definition["endpoints"]:
        path = endpoint_def["path"]
        method = endpoint_def["method"].upper()
        response_data = endpoint_def.get("response", {})
        status_code = endpoint_def.get("status_code", 200)
        delay = endpoint_def.get("delay", 0)

        def make_handler(response_data, status_code, delay):
            async def handler(request: Request):
                if delay > 0:
                    await asyncio.sleep(delay)
                return JSONResponse(
                    content=response_data,
                    status_code=status_code,
                )

            return handler

        handler = make_handler(response_data, status_code, delay)

        if method in SUPPORTED_METHODS:
            app.add_api_route(path, handler, methods=[method])
        else:
            logger.warning(
                "Method '%s' is not supported for path '%s'. Using GET as fallback.",
                method,
                path,
            )
            app.add_api_route(path, handler, methods=["GET"])

    return app


def main():
    parser = argparse.ArgumentParser(description="Mock API Server CLI")
    parser.add_argument(
        "definition_file", help="API definition file (JSON or YAML)"
    )
    parser.add_argument(
        "--port", "-p", type=int, default=8000, help="Server port (default: 8000)"
    )
    parser.add_argument(
        "--host", "-H", default="127.0.0.1", help="Server host (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--cors", action="store_true", help="Enable CORS for all origins"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload when the definition file changes",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )

    try:
        api_definition = load_api_definition(args.definition_file)
        validate_api_definition(api_definition)
        logger.info("API definition loaded from: %s", args.definition_file)
        logger.info("Endpoints found: %d", len(api_definition["endpoints"]))

        if args.cors:
            logger.info("CORS enabled for all origins")

        app = create_mock_server(api_definition, enable_cors=args.cors)

        logger.info("Starting server at %s:%d", args.host, args.port)
        uvicorn.run(
            app,
            host=args.host,
            port=args.port,
            reload=args.reload,
            reload_dirs=[str(Path(args.definition_file).parent)] if args.reload else None,
        )

    except Exception as e:
        logger.error("Error: %s", e)
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
