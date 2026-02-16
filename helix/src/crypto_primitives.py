"""
Standard Cryptographic Primitives
Wrappers for proven cryptographic algorithms (ECDH, ChaCha20-Poly1305, HKDF, PBKDF2).
"""

import os
import secrets
from typing import Tuple, Optional

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.backends import default_backend


class ECDHKeyExchange:
    """Elliptic Curve Diffie-Hellman key exchange using Curve25519."""
    
    @staticmethod
    def generate_keypair() -> Tuple[ec.EllipticCurvePrivateKey, bytes]:
        """
        Generate an ephemeral ECDH key pair.
        
        Returns:
            Tuple of (private_key object, public_key bytes)
        """
        private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
        
        public_key = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.X962,
            format=serialization.PublicFormat.UncompressedPoint
        )
        
        return private_key, public_key
    
    @staticmethod
    def compute_shared_secret(private_key: ec.EllipticCurvePrivateKey, 
                             peer_public_key_bytes: bytes) -> bytes:
        """
        Compute shared secret from private key and peer's public key.
        
        Args:
            private_key: Own private key
            peer_public_key_bytes: Peer's public key bytes
            
        Returns:
            Shared secret bytes
        """
        # Load peer's public key
        peer_public_key = ec.EllipticCurvePublicKey.from_encoded_point(
            ec.SECP256R1(), 
            peer_public_key_bytes
        )
        
        # Compute shared secret
        shared_key = private_key.exchange(ec.ECDH(), peer_public_key)
        
        return shared_key


class KeyDerivation:
    """Key derivation functions (PBKDF2 and HKDF)."""
    
    @staticmethod
    def pbkdf2(password: str, salt: bytes, length: int = 32, 
               iterations: int = 100000) -> bytes:
        """
        Derive key from password using PBKDF2-HMAC-SHA256.
        
        Args:
            password: User password
            salt: Salt bytes
            length: Desired key length
            iterations: Number of iterations
            
        Returns:
            Derived key
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=length,
            salt=salt,
            iterations=iterations,
            backend=default_backend()
        )
        
        return kdf.derive(password.encode('utf-8'))
    
    @staticmethod
    def hkdf(input_key_material: bytes, salt: Optional[bytes] = None, 
             info: bytes = b'', length: int = 32) -> bytes:
        """
        Derive key using HKDF-SHA256.
        
        Args:
            input_key_material: Input key material (e.g., ECDH shared secret)
            salt: Optional salt (uses zeros if None)
            info: Context/application-specific info
            length: Desired output length
            
        Returns:
            Derived key
        """
        if salt is None:
            salt = b'\x00' * 32
        
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=length,
            salt=salt,
            info=info,
            backend=default_backend()
        )
        
        return hkdf.derive(input_key_material)
    
    @staticmethod
    def multi_source_derive(ecdh_secret: bytes, password_key: Optional[bytes] = None,
                           chaos_seed: Optional[bytes] = None, dna_key: Optional[bytes] = None,
                           salt: bytes = b'', info: bytes = b'session_key') -> bytes:
        """
        Derive a key from multiple sources (ECDH, password, chaos, DNA).
        
        Args:
            ecdh_secret: ECDH shared secret
            password_key: Optional PBKDF2 output from password
            chaos_seed: Optional chaos-derived material
            dna_key: Optional DNA-derived material
            salt: Salt for HKDF
            info: Context info
            
        Returns:
            Final derived session key
        """
        # Combine all sources
        combined = ecdh_secret
        
        if password_key:
            combined += password_key
        if chaos_seed:
            combined += chaos_seed
        if dna_key:
            combined += dna_key
        
        # Use HKDF to produce final key
        return KeyDerivation.hkdf(combined, salt=salt, info=info, length=32)


class AEADCipher:
    """Authenticated Encryption with Associated Data using ChaCha20-Poly1305."""
    
    def __init__(self, key: bytes):
        """
        Initialize cipher with key.
        
        Args:
            key: 32-byte encryption key
        """
        if len(key) != 32:
            raise ValueError("Key must be 32 bytes")
        
        self.cipher = ChaCha20Poly1305(key)
    
    def encrypt(self, plaintext: bytes, associated_data: Optional[bytes] = None,
                nonce: Optional[bytes] = None) -> Tuple[bytes, bytes]:
        """
        Encrypt plaintext with optional associated data.
        
        Args:
            plaintext: Data to encrypt
            associated_data: Additional authenticated data (not encrypted)
            nonce: 12-byte nonce (generated if None)
            
        Returns:
            Tuple of (ciphertext, nonce)
        """
        if nonce is None:
            nonce = secrets.token_bytes(12)
        elif len(nonce) != 12:
            raise ValueError("Nonce must be 12 bytes")
        
        ciphertext = self.cipher.encrypt(nonce, plaintext, associated_data)
        
        return ciphertext, nonce
    
    def decrypt(self, ciphertext: bytes, nonce: bytes, 
                associated_data: Optional[bytes] = None) -> bytes:
        """
        Decrypt ciphertext and verify associated data.
        
        Args:
            ciphertext: Encrypted data (includes Poly1305 tag)
            nonce: 12-byte nonce used for encryption
            associated_data: Additional authenticated data
            
        Returns:
            Plaintext
            
        Raises:
            cryptography.exceptions.InvalidTag: If authentication fails
        """
        if len(nonce) != 12:
            raise ValueError("Nonce must be 12 bytes")
        
        return self.cipher.decrypt(nonce, ciphertext, associated_data)


class SecureRandom:
    """Cryptographically secure random number generation."""
    
    @staticmethod
    def bytes(length: int) -> bytes:
        """Generate random bytes."""
        return secrets.token_bytes(length)
    
    @staticmethod
    def token(length: int = 32) -> str:
        """Generate random hex token."""
        return secrets.token_hex(length)
    
    @staticmethod
    def nonce(length: int = 12) -> bytes:
        """Generate nonce for ChaCha20."""
        return secrets.token_bytes(length)


# Convenience functions
def generate_ecdh_keypair() -> Tuple[ec.EllipticCurvePrivateKey, bytes]:
    """Generate ECDH key pair."""
    return ECDHKeyExchange.generate_keypair()


def derive_shared_secret(private_key: ec.EllipticCurvePrivateKey, 
                        peer_public: bytes) -> bytes:
    """Derive ECDH shared secret."""
    return ECDHKeyExchange.compute_shared_secret(private_key, peer_public)


def derive_key_hkdf(secret: bytes, salt: bytes = b'', info: bytes = b'') -> bytes:
    """Derive key using HKDF."""
    return KeyDerivation.hkdf(secret, salt, info)


def derive_key_password(password: str, salt: bytes) -> bytes:
    """Derive key from password."""
    return KeyDerivation.pbkdf2(password, salt)
