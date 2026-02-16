"""
REST API Server
Flask-based REST API for the DNA-Chaos Hybrid Encryption Protocol.
"""

import os
import base64
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Optional

from src.dna_crypto import DNACrypto, generate_certificate
from src.handshake import HandshakeProtocol
from src.encryption_engine import get_encryption_engine
from src.session_manager import get_session_manager


# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Global instances
session_manager = get_session_manager()
encryption_engine = get_encryption_engine()

# Server DNA certificate (load from file or generate)
SERVER_DNA_CERT = None


def load_or_generate_certificate(cert_path: Optional[str] = None) -> str:
    """Load or generate server DNA certificate."""
    global SERVER_DNA_CERT
    
    if cert_path and os.path.exists(cert_path):
        with open(cert_path, 'r') as f:
            SERVER_DNA_CERT = f.read().strip()
    else:
        SERVER_DNA_CERT = generate_certificate(length=512)
        
        # Save if path provided
        if cert_path:
            os.makedirs(os.path.dirname(cert_path), exist_ok=True)
            with open(cert_path, 'w') as f:
                f.write(SERVER_DNA_CERT)
    
    return SERVER_DNA_CERT


# Error handlers
@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request', 'message': str(error)}), 400


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found', 'message': str(error)}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error', 'message': str(error)}), 500


# Health check
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'active_sessions': session_manager.get_session_count()
    })


# Handshake endpoints
@app.route('/handshake/initiate', methods=['POST'])
def initiate_handshake():
    """
    Initiate handshake (ClientHello).
    
    Request body:
        {
            "client_pub": "base64 of DNA-encoded client public key",
            "client_nonce": "base64 of DNA-encoded chaotic nonce",
            "cipher_suites": ["CHACHA20_POLY1305"]
        }
    
    Response:
        {
            "session_id": "unique session identifier",
            "server_pub": "base64 of DNA-encoded server public key",
            "server_nonce": "base64 of DNA-encoded chaotic nonce",
            "server_key_exchange": "base64 of encrypted ServerKeyExchange"
        }
    """
    try:
        data = request.get_json()
        
        # Validate input
        if not all(k in data for k in ['client_pub', 'client_nonce']):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Decode base64
        client_pub_dna = base64.b64decode(data['client_pub'])
        client_nonce_dna = base64.b64decode(data['client_nonce'])
        
        # Initialize handshake protocol
        handshake = HandshakeProtocol(SERVER_DNA_CERT)
        
        # Process ClientHello
        session = handshake.process_client_hello(client_pub_dna, client_nonce_dna)
        
        # Create ServerHello
        server_hello = handshake.create_server_hello(session)
        
        # Encode response
        response = {
            'session_id': session.session_id,
            'server_pub': base64.b64encode(server_hello['server_public_dna']).decode(),
            'server_nonce': base64.b64encode(server_hello['server_nonce_dna']).decode(),
            'server_key_exchange': base64.b64encode(server_hello['server_key_exchange']).decode()
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/handshake/complete', methods=['POST'])
def complete_handshake():
    """
    Complete handshake (ClientFinished).
    
    Request body:
        {
            "session_id": "session identifier",
            "client_finished": "base64 of encrypted ClientFinished",
            "password": "optional password"
        }
    
    Response:
        {
            "status": "handshake_complete",
            "session_expiry": timestamp
        }
    """
    try:
        data = request.get_json()
        
        if not all(k in data for k in ['session_id', 'client_finished']):
            return jsonify({'error': 'Missing required fields'}), 400
        
        session_id = data['session_id']
        session = session_manager.get_session(session_id)
        
        if session is None:
            return jsonify({'error': 'Session not found'}), 404
        
        # Derive session key
        handshake = HandshakeProtocol(SERVER_DNA_CERT)
        password = data.get('password')
        session_key = handshake.derive_session_key(session, password)
        
        # Decode ClientFinished
        client_finished = base64.b64decode(data['client_finished'])
        nonce = client_finished[:12]
        ciphertext = client_finished[12:]
        
        # Create handshake transcript
        transcript = (session.client_public + session.client_nonce +
                     session.server_public + session.server_nonce)
        
        # Verify ClientFinished
        if not handshake.verify_client_finished(session, nonce, ciphertext, transcript):
            return jsonify({'error': 'Handshake verification failed'}), 401
        
        return jsonify({
            'status': 'handshake_complete',
            'session_expiry': session.expires_at
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Encryption endpoints
@app.route('/encrypt', methods=['POST'])
def encrypt_data():
    """
    Encrypt data using established session with full 3-layer protection.
    Always applies: DNA encoding -> Chaos mixing -> ChaCha20-Poly1305
    
    Request body:
        {
            "session_id": "session identifier",
            "plaintext": "base64 of plaintext data"
        }
    
    Response:
        {
            "ciphertext": "base64 of encrypted data",
            "nonce": "base64 of nonce",
            "aad": "base64 of additional authenticated data",
            "counter": message_counter
        }
    """
    try:
        data = request.get_json()
        
        if not all(k in data for k in ['session_id', 'plaintext']):
            return jsonify({'error': 'Missing required fields'}), 400
        
        session_id = data['session_id']
        plaintext = base64.b64decode(data['plaintext'])
        
        # Encrypt with full protection
        result = encryption_engine.encrypt(session_id, plaintext)
        
        # Encode response
        response = {
            'ciphertext': base64.b64encode(result['ciphertext']).decode(),
            'nonce': base64.b64encode(result['nonce']).decode(),
            'aad': base64.b64encode(result['aad']).decode(),
            'counter': result['counter']
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/decrypt', methods=['POST'])
def decrypt_data():
    """
    Decrypt data using full 3-layer protection.
    
    Request body:
        {
            "session_id": "session identifier",
            "ciphertext": "base64",
            "nonce": "base64",
            "aad": "base64"
        }
    
    Response:
        {
            "plaintext": "base64"
        }
    """
    try:
        data = request.get_json()
        
        required = ['session_id', 'ciphertext', 'nonce', 'aad']
        if not all(k in data for k in required):
            return jsonify({'error': 'Missing required fields'}), 400
        
        session_id = data['session_id']
        ciphertext = base64.b64decode(data['ciphertext'])
        nonce = base64.b64decode(data['nonce'])
        aad = base64.b64decode(data['aad'])
        
        # Decrypt with full protection
        plaintext = encryption_engine.decrypt(
            session_id, ciphertext, nonce, aad
        )
        
        response = {
            'plaintext': base64.b64encode(plaintext).decode()
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Session management
@app.route('/session/close', methods=['POST'])
def close_session():
    """
    Close a session.
    
    Request body:
        {
            "session_id": "session identifier"
        }
    
    Response:
        {
            "status": "session_closed"
        }
    """
    try:
        data = request.get_json()
        
        if 'session_id' not in data:
            return jsonify({'error': 'Missing session_id'}), 400
        
        session_id = data['session_id']
        
        if session_manager.delete_session(session_id):
            return jsonify({'status': 'session_closed'}), 200
        else:
            return jsonify({'error': 'Session not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/session/list', methods=['GET'])
def list_sessions():
    """List all active sessions (admin endpoint)."""
    try:
        sessions = session_manager.list_sessions()
        return jsonify({
            'count': len(sessions),
            'sessions': sessions
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def run_server(host: str = '127.0.0.1', port: int = 5000, 
               cert_path: Optional[str] = None, debug: bool = False):
    """
    Run the API server.
    
    Args:
        host: Host address
        port: Port number
        cert_path: Path to DNA certificate file
        debug: Enable debug mode
    """
    # Load certificate
    load_or_generate_certificate(cert_path)
    
    print(f"CipherLand API Server starting on {host}:{port}")
    print(f"Server DNA certificate loaded ({len(SERVER_DNA_CERT)} nucleotides)")
    
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    import sys
    
    # Load config from environment
    from dotenv import load_dotenv
    load_dotenv()
    
    host = os.getenv('API_HOST', '127.0.0.1')
    port = int(os.getenv('API_PORT', 5000))
    cert_path = os.getenv('DNA_CERTIFICATE_PATH', 'certificates/server_dna.dat')
    
    run_server(host, port, cert_path, debug=True)
