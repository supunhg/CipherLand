"""
CipherLand Client Library
Python client for interacting with the CipherLand API.
"""

import base64
import hashlib
import requests
from typing import Optional, Tuple, Any

from src.dna_crypto import DNACrypto
from src.handshake import HandshakeProtocol
from src.crypto_primitives import ECDHKeyExchange


class CipherLandClient:
    """Client for the DNA-Chaos Hybrid Encryption Protocol."""
    
    def __init__(self, server_url: str = "http://127.0.0.1:5000"):
        """
        Initialize client.
        
        Args:
            server_url: Base URL of the CipherLand API server
        """
        self.server_url = server_url.rstrip('/')
        self.session_id: Optional[str] = None
        self.session_key: Optional[bytes] = None
        self.client_private: Optional[Any] = None
        self.client_nonce: Optional[bytes] = None
        self.server_nonce: Optional[bytes] = None
        self.handshake_transcript: Optional[bytes] = None
        
        self.dna = DNACrypto()
    
    def connect(self, password: Optional[str] = None) -> bool:
        """
        Establish a secure session with the server.
        
        Args:
            password: Optional password for additional security
            
        Returns:
            True if successful
        """
        # Create dummy certificate for client (in real usage, load from file)
        from src.dna_crypto import generate_certificate
        client_dna_cert = generate_certificate(length=512)
        
        # Create handshake helper
        handshake = HandshakeProtocol(client_dna_cert)
        
        # Step 1: Create ClientHello
        dna_pub, dna_nonce, raw_pub, private_key = handshake.create_client_hello()
        
        self.client_private = private_key
        self.client_nonce = self.dna.decode(dna_nonce.decode())
        
        # Send ClientHello
        response = requests.post(
            f"{self.server_url}/handshake/initiate",
            json={
                'client_pub': base64.b64encode(dna_pub).decode(),
                'client_nonce': base64.b64encode(dna_nonce).decode(),
                'cipher_suites': ['CHACHA20_POLY1305']
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Handshake initiation failed: {response.json()}")
        
        data = response.json()
        self.session_id = data['session_id']
        
        # Step 2: Process ServerHello
        server_pub_dna = base64.b64decode(data['server_pub'])
        server_nonce_dna = base64.b64decode(data['server_nonce'])
        server_key_exchange = base64.b64decode(data['server_key_exchange'])
        
        server_pub, server_nonce, ecdh_secret = handshake.process_server_hello(
            server_pub_dna,
            server_nonce_dna,
            server_key_exchange,
            self.client_nonce,
            self.client_private
        )
        
        self.server_nonce = server_nonce
        
        # Step 3: Derive session key
        # We need to replicate the session structure
        from src.session_manager import SessionData
        import time
        
        session = SessionData(
            session_id=self.session_id,
            created_at=time.time(),
            expires_at=time.time() + 3600,
            client_nonce=self.client_nonce,
            server_nonce=server_nonce,
            ecdh_secret=ecdh_secret,
            server_dna_cert=None  # Client doesn't know server cert
        )
        
        self.session_key = handshake.derive_session_key(session, password)
        
        # Step 4: Create and send ClientFinished
        self.handshake_transcript = raw_pub + self.client_nonce + server_pub + server_nonce
        
        nonce, ciphertext = handshake.create_client_finished(
            self.session_key,
            self.handshake_transcript
        )
        
        client_finished = nonce + ciphertext
        
        response = requests.post(
            f"{self.server_url}/handshake/complete",
            json={
                'session_id': self.session_id,
                'client_finished': base64.b64encode(client_finished).decode(),
                'password': password
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Handshake completion failed: {response.json()}")
        
        print(f"✓ Secure session established: {self.session_id}")
        return True
    
    def encrypt(self, plaintext: bytes) -> dict:
        """
        Encrypt data with full 3-layer protection.
        Always applies: DNA encoding -> Chaos mixing -> ChaCha20-Poly1305
        
        Args:
            plaintext: Data to encrypt
            
        Returns:
            Encryption result dictionary
        """
        if not self.session_id:
            raise Exception("No active session. Call connect() first.")
        
        response = requests.post(
            f"{self.server_url}/encrypt",
            json={
                'session_id': self.session_id,
                'plaintext': base64.b64encode(plaintext).decode()
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Encryption failed: {response.json()}")
        
        return response.json()
    
    def decrypt(self, ciphertext: str, nonce: str, aad: str) -> bytes:
        """
        Decrypt data with full 3-layer protection.
        
        Args:
            ciphertext: Base64-encoded ciphertext
            nonce: Base64-encoded nonce
            aad: Base64-encoded additional data
            
        Returns:
            Decrypted plaintext
        """
        if not self.session_id:
            raise Exception("No active session. Call connect() first.")
        
        response = requests.post(
            f"{self.server_url}/decrypt",
            json={
                'session_id': self.session_id,
                'ciphertext': ciphertext,
                'nonce': nonce,
                'aad': aad
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Decryption failed: {response.json()}")
        
        data = response.json()
        return base64.b64decode(data['plaintext'])
    
    def close(self) -> bool:
        """
        Close the session.
        
        Returns:
            True if successful
        """
        if not self.session_id:
            return False
        
        response = requests.post(
            f"{self.server_url}/session/close",
            json={'session_id': self.session_id}
        )
        
        self.session_id = None
        self.session_key = None
        
        return response.status_code == 200
    
    def encrypt_text(self, text: str) -> dict:
        """Encrypt text string with full 3-layer protection."""
        return self.encrypt(text.encode('utf-8'))
    
    def decrypt_text(self, ciphertext: str, nonce: str, aad: str) -> str:
        """Decrypt to text string."""
        plaintext = self.decrypt(ciphertext, nonce, aad)
        return plaintext.decode('utf-8')
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
