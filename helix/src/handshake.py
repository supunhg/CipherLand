"""
Handshake Protocol
Implements the DNA-Chaos handshake for establishing secure sessions.
"""

import time
import hashlib
import struct
from typing import Tuple, Optional, Dict, Any

from src.dna_crypto import DNACrypto
from src.chaos_crypto import ChaosCrypto
from src.crypto_primitives import (
    ECDHKeyExchange, KeyDerivation, AEADCipher, SecureRandom
)
from src.session_manager import SessionData, get_session_manager


class HandshakeProtocol:
    """Handles the handshake phase between client and server."""
    
    def __init__(self, server_dna_certificate: str):
        """
        Initialize handshake protocol.
        
        Args:
            server_dna_certificate: Server's DNA certificate
        """
        self.server_dna_cert = server_dna_certificate
        self.dna = DNACrypto()
        self.chaos = ChaosCrypto()
        self.session_manager = get_session_manager()
    
    def create_client_hello(self) -> Tuple[bytes, bytes, bytes, Any]:
        """
        Create ClientHello message.
        
        Returns:
            Tuple of (dna_encoded_public_key, dna_encoded_nonce, 
                     raw_public_key, private_key)
        """
        # Generate ECDH keypair
        private_key, public_key = ECDHKeyExchange.generate_keypair()
        
        # Generate chaotic nonce
        timestamp = struct.pack('!d', time.time())
        random_salt = SecureRandom.bytes(16)
        chaos_seed = timestamp + random_salt
        nonce = self.chaos.generate_nonce(chaos_seed, length=16)
        
        # DNA encode public key and nonce
        dna_public = self.dna.encode(public_key)
        dna_nonce = self.dna.encode(nonce)
        
        return dna_public.encode(), dna_nonce.encode(), public_key, private_key
    
    def process_client_hello(self, dna_public_key: bytes, 
                            dna_nonce: bytes) -> SessionData:
        """
        Process ClientHello and create session.
        
        Args:
            dna_public_key: DNA-encoded client public key
            dna_nonce: DNA-encoded client nonce
            
        Returns:
            New SessionData
        """
        # Decode DNA
        client_public = self.dna.decode(dna_public_key.decode())
        client_nonce = self.dna.decode(dna_nonce.decode())
        
        # Create session
        session = self.session_manager.create_session()
        session.client_public = client_public
        session.client_nonce = client_nonce
        
        return session
    
    def create_server_hello(self, session: SessionData) -> Dict[str, bytes]:
        """
        Create ServerHello message.
        
        Args:
            session: Session data
            
        Returns:
            Dictionary with server_public_dna, server_nonce_dna, 
            server_key_exchange
        """
        # Generate server ECDH keypair
        server_private, server_public = ECDHKeyExchange.generate_keypair()
        
        # Generate server chaotic nonce
        timestamp = struct.pack('!d', time.time())
        random_salt = SecureRandom.bytes(16)
        chaos_seed = timestamp + random_salt + session.client_nonce
        server_nonce = self.chaos.generate_nonce(chaos_seed, length=16)
        
        # Compute ECDH shared secret
        ecdh_secret = ECDHKeyExchange.compute_shared_secret(
            server_private, session.client_public
        )
        
        # Derive temporary key
        salt = session.client_nonce + server_nonce
        temp_key = KeyDerivation.hkdf(
            ecdh_secret, 
            salt=salt, 
            info=b'temp_key',
            length=32
        )
        
        # Update session
        session.server_private = server_private
        session.server_public = server_public
        session.server_nonce = server_nonce
        session.ecdh_secret = ecdh_secret
        session.temp_key = temp_key
        session.server_dna_cert = self.server_dna_cert
        
        # Create ServerKeyExchange (proves server identity)
        server_key_exchange = self._create_server_key_exchange(session)
        
        # DNA encode
        dna_public = self.dna.encode(server_public).encode()
        dna_nonce = self.dna.encode(server_nonce).encode()
        
        return {
            'server_public_dna': dna_public,
            'server_nonce_dna': dna_nonce,
            'server_key_exchange': server_key_exchange
        }
    
    def _create_server_key_exchange(self, session: SessionData) -> bytes:
        """
        Create ServerKeyExchange proving server knows DNA certificate.
        
        Args:
            session: Session data with temp_key
            
        Returns:
            Encrypted ServerKeyExchange data
        """
        # Create DNA-MAC from certificate
        dna_mac = self._compute_dna_mac(
            self.server_dna_cert,
            session.temp_key,
            session.client_nonce + session.server_nonce
        )
        
        # Create payload: certificate_id + dna_mac + timestamp
        cert_hash = hashlib.sha256(self.server_dna_cert.encode()).digest()[:16]
        timestamp = struct.pack('!d', time.time())
        payload = cert_hash + dna_mac.encode() + timestamp
        
        # Encrypt with temp_key
        cipher = AEADCipher(session.temp_key)
        ciphertext, nonce = cipher.encrypt(
            payload,
            associated_data=session.client_nonce + session.server_nonce
        )
        
        # Return nonce + ciphertext
        return nonce + ciphertext
    
    def _compute_dna_mac(self, dna_cert: str, key: bytes, 
                        transcript: bytes) -> str:
        """
        Compute DNA-based MAC.
        
        Args:
            dna_cert: DNA certificate
            key: Key material
            transcript: Handshake transcript
            
        Returns:
            DNA MAC sequence
        """
        # Convert DNA cert to bytes
        cert_bytes = self.dna.decode(dna_cert)
        
        # Mix with key using chaos
        seed = key + transcript
        mixed = self.chaos.xor_mix(cert_bytes, seed)
        
        # Permute using chaos
        permuted = self.chaos.permute_bytes(mixed, seed)
        
        # Hash and re-encode to DNA
        hashed = hashlib.sha256(permuted).digest()[:16]
        dna_mac = self.dna.encode(hashed)
        
        return dna_mac
    
    def process_server_hello(self, dna_public_key: bytes, dna_nonce: bytes,
                            server_key_exchange: bytes, client_nonce: bytes,
                            client_private: Any) -> Tuple[bytes, bytes, bytes]:
        """
        Process ServerHello (client side).
        
        Args:
            dna_public_key: DNA-encoded server public key
            dna_nonce: DNA-encoded server nonce
            server_key_exchange: Encrypted server key exchange
            client_nonce: Client's nonce
            client_private: Client's private key
            
        Returns:
            Tuple of (server_public, server_nonce, ecdh_secret)
        """
        # Decode DNA
        server_public = self.dna.decode(dna_public_key.decode())
        server_nonce = self.dna.decode(dna_nonce.decode())
        
        # Compute ECDH shared secret
        ecdh_secret = ECDHKeyExchange.compute_shared_secret(
            client_private, server_public
        )
        
        # Derive temp key
        salt = client_nonce + server_nonce
        temp_key = KeyDerivation.hkdf(
            ecdh_secret,
            salt=salt,
            info=b'temp_key',
            length=32
        )
        
        # Verify ServerKeyExchange
        nonce = server_key_exchange[:12]
        ciphertext = server_key_exchange[12:]
        
        cipher = AEADCipher(temp_key)
        try:
            payload = cipher.decrypt(
                ciphertext,
                nonce,
                associated_data=client_nonce + server_nonce
            )
            # Successfully decrypted - server is authenticated
        except Exception as e:
            raise ValueError(f"Server authentication failed: {e}")
        
        return server_public, server_nonce, ecdh_secret
    
    def derive_session_key(self, session: SessionData, 
                          password: Optional[str] = None) -> bytes:
        """
        Derive final session key from all entropy sources.
        
        Args:
            session: Session data with ECDH secret
            password: Optional password for additional security
            
        Returns:
            32-byte session key
        """
        # Collect entropy sources
        sources = [session.ecdh_secret]
        
        # Add password-derived key if provided
        if password:
            salt = session.client_nonce + session.server_nonce
            pwd_key = KeyDerivation.pbkdf2(password, salt, length=32)
            sources.append(pwd_key)
        
        # Add chaos-derived material
        chaos_seed = (session.client_nonce + session.server_nonce + 
                     session.ecdh_secret)
        chaos_material = self.chaos.generate_sequence(chaos_seed, 32)
        sources.append(chaos_material)
        
        # Add DNA-derived material if certificate available
        if session.server_dna_cert:
            dna_bytes = self.dna.decode(session.server_dna_cert[:64])
            sources.append(dna_bytes)
        
        # Combine all sources
        combined = b''.join(sources)
        
        # Derive final session key with HKDF
        salt = session.client_nonce + session.server_nonce
        session_key = KeyDerivation.hkdf(
            combined,
            salt=salt,
            info=b'session_key',
            length=32
        )
        
        session.session_key = session_key
        return session_key
    
    def create_client_finished(self, session_key: bytes, 
                               handshake_transcript: bytes) -> Tuple[bytes, bytes]:
        """
        Create ClientFinished message.
        
        Args:
            session_key: Derived session key
            handshake_transcript: Hash of all handshake messages
            
        Returns:
            Tuple of (nonce, ciphertext)
        """
        # Hash the transcript
        transcript_hash = hashlib.sha256(handshake_transcript).digest()
        
        # Encrypt with session key
        cipher = AEADCipher(session_key)
        ciphertext, nonce = cipher.encrypt(
            transcript_hash,
            associated_data=b'client_finished'
        )
        
        return nonce, ciphertext
    
    def verify_client_finished(self, session: SessionData, nonce: bytes,
                               ciphertext: bytes, 
                               handshake_transcript: bytes) -> bool:
        """
        Verify ClientFinished message.
        
        Args:
            session: Session with session_key
            nonce: Nonce from ClientFinished
            ciphertext: Encrypted transcript hash
            handshake_transcript: Expected transcript
            
        Returns:
            True if valid
        """
        cipher = AEADCipher(session.session_key)
        
        try:
            decrypted = cipher.decrypt(
                ciphertext,
                nonce,
                associated_data=b'client_finished'
            )
            
            expected_hash = hashlib.sha256(handshake_transcript).digest()
            
            if decrypted == expected_hash:
                session.handshake_complete = True
                return True
            
            return False
            
        except Exception:
            return False
