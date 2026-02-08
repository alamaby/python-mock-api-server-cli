#!/usr/bin/env python3
"""
Mock API Server CLI

Alat untuk membaca file JSON/YAML yang berisi definisi API endpoint
dan menjalankan server lokal yang menyediakan endpoint sesuai definisi tersebut.
"""

import argparse
import json
import yaml
import asyncio
from pathlib import Path
from fastapi import FastAPI, Request, Response
import uvicorn


def load_api_definition(file_path):
    """Load API definition from JSON or YAML file"""
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        if file_path.suffix.lower() in ['.yaml', '.yml']:
            return yaml.safe_load(f)
        elif file_path.suffix.lower() == '.json':
            return json.load(f)
        else:
            raise ValueError(f"Format file tidak didukung: {file_path.suffix}")


def validate_api_definition(definition):
    """Validasi struktur definisi API"""
    if not isinstance(definition, dict):
        raise ValueError("Definisi API harus berupa objek JSON/YAML")
    
    if 'endpoints' not in definition:
        raise ValueError("Definisi API harus memiliki properti 'endpoints'")
    
    if not isinstance(definition['endpoints'], list):
        raise ValueError("Properti 'endpoints' harus berupa array")
    
    for i, endpoint in enumerate(definition['endpoints']):
        if not isinstance(endpoint, dict):
            raise ValueError(f"Endpoint ke-{i} harus berupa objek")
        
        if 'path' not in endpoint:
            raise ValueError(f"Endpoint ke-{i} harus memiliki properti 'path'")
        
        if 'method' not in endpoint:
            raise ValueError(f"Endpoint ke-{i} harus memiliki properti 'method'")


def create_mock_server(api_definition):
    """Membuat server FastAPI dengan endpoint sesuai definisi"""
    app = FastAPI(
        title="Mock API Server",
        description="API mock server yang dibuat dari definisi JSON/YAML",
        version="1.0.0"
    )
    
    @app.get("/")
    def home():
        return {"message": "Mock API Server berjalan", "endpoints_count": len(api_definition['endpoints'])}
    
    # Membuat endpoint dinamis berdasarkan definisi
    for endpoint_def in api_definition['endpoints']:
        path = endpoint_def['path']
        method = endpoint_def['method'].upper()
        response_data = endpoint_def.get('response', {})
        status_code = endpoint_def.get('status_code', 200)
        delay = endpoint_def.get('delay', 0)
        
        # Membuat handler untuk endpoint dengan closure yang benar
        def make_handler(response_data, status_code, delay):
            async def handler(request: Request):
                if delay > 0:
                    await asyncio.sleep(delay)
                
                return Response(
                    content=json.dumps(response_data),
                    status_code=status_code,
                    media_type="application/json"
                )
            
            return handler
        
        handler = make_handler(response_data, status_code, delay)
        
        # Menambahkan endpoint ke aplikasi berdasarkan method
        if method == 'GET':
            app.add_api_route(path, handler, methods=['GET'])
        elif method == 'POST':
            app.add_api_route(path, handler, methods=['POST'])
        elif method == 'PUT':
            app.add_api_route(path, handler, methods=['PUT'])
        elif method == 'DELETE':
            app.add_api_route(path, handler, methods=['DELETE'])
        elif method == 'PATCH':
            app.add_api_route(path, handler, methods=['PATCH'])
        else:
            print(f"Method '{method}' tidak didukung untuk path '{path}'. Menggunakan GET sebagai fallback.")
            app.add_api_route(path, handler, methods=['GET'])
    
    return app


def main():
    parser = argparse.ArgumentParser(description='Mock API Server')
    parser.add_argument('definition_file', help='File definisi API (JSON atau YAML)')
    parser.add_argument('--port', '-p', type=int, default=8000, help='Port server (default: 8000)')
    parser.add_argument('--host', '-H', default='127.0.0.1', help='Host server (default: 127.0.0.1)')
    
    args = parser.parse_args()
    
    try:
        api_definition = load_api_definition(args.definition_file)
        validate_api_definition(api_definition)
        print(f"Definisi API dimuat dari: {args.definition_file}")
        print(f"Jumlah endpoint ditemukan: {len(api_definition['endpoints'])}")
        
        app = create_mock_server(api_definition)
        
        print(f"Menjalankan server di {args.host}:{args.port}")
        uvicorn.run(app, host=args.host, port=args.port)
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())