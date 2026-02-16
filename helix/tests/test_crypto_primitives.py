"""
Unit Tests for Cryptographic Primitives
"""

import pytest
from src.crypto_primitives import (
    ECDHKeyExchange, KeyDerivation, AEADCipher, SecureRandom
)


class TestECDHKeyExchange:
    """Test ECDH key exchange."""
    
    def test_generate_keypair(self):
        """Test keypair generation."""
        private_key, public_key = ECDHKeyExchange.generate_keypair()
        
        assert private_key is not None
        assert len(public_key) > 0
    
    def test_shared_secret_agreement(self):
        """Test that both parties derive the same shared secret."""
        # Alice generates keypair
        alice_private, alice_public = ECDHKeyExchange.generate_keypair()
        
        # Bob generates keypair
        bob_private, bob_public = ECDHKeyExchange.generate_keypair()
        
        # Alice computes shared secret
        alice_shared = ECDHKeyExchange.compute_shared_secret(alice_private, bob_public)
        
        # Bob computes shared secret
        bob_shared = ECDHKeyExchange.compute_shared_secret(bob_private, alice_public)
        
        # Should be the same
        assert alice_shared == bob_shared


class TestKeyDerivation:
    """Test key derivation functions."""
    
    def test_pbkdf2_deterministic(self):
        """Test that PBKDF2 is deterministic."""
        password = "my_password"
        salt = b"salt123"
        
        key1 = KeyDerivation.pbkdf2(password, salt)
        key2 = KeyDerivation.pbkdf2(password, salt)
        
        assert key1 == key2
    
    def test_pbkdf2_different_passwords(self):
        """Test that different passwords produce different keys."""
        salt = b"salt"
        
        key1 = KeyDerivation.pbkdf2("password1", salt)
        key2 = KeyDerivation.pbkdf2("password2", salt)
        
        assert key1 != key2
    
    def test_hkdf_deterministic(self):
        """Test that HKDF is deterministic."""
        ikm = b"input_key_material"
        salt = b"salt"
        info = b"info"
        
        key1 = KeyDerivation.hkdf(ikm, salt, info)
        key2 = KeyDerivation.hkdf(ikm, salt, info)
        
        assert key1 == key2
    
    def test_hkdf_different_input(self):
        """Test that different inputs produce different keys."""
        salt = b"salt"
        
        key1 = KeyDerivation.hkdf(b"ikm1", salt)
        key2 = KeyDerivation.hkdf(b"ikm2", salt)
        
        assert key1 != key2
    
    def test_multi_source_derive(self):
        """Test multi-source key derivation."""
        ecdh_secret = b"ecdh_secret_data"
        password_key = b"password_derived_key"
        
        key = KeyDerivation.multi_source_derive(
            ecdh_secret,
            password_key=password_key
        )
        
        assert len(key) == 32


class TestAEADCipher:
    """Test authenticated encryption."""
    
    def test_encrypt_decrypt(self):
        """Test basic encryption and decryption."""
        key = SecureRandom.bytes(32)
        cipher = AEADCipher(key)
        
        plaintext = b"Secret message"
        ciphertext, nonce = cipher.encrypt(plaintext)
        
        decrypted = cipher.decrypt(ciphertext, nonce)
        
        assert decrypted == plaintext
    
    def test_with_associated_data(self):
        """Test encryption with additional authenticated data."""
        key = SecureRandom.bytes(32)
        cipher = AEADCipher(key)
        
        plaintext = b"Secret"
        aad = b"Additional data"
        
        ciphertext, nonce = cipher.encrypt(plaintext, associated_data=aad)
        decrypted = cipher.decrypt(ciphertext, nonce, associated_data=aad)
        
        assert decrypted == plaintext
    
    def test_authentication_failure(self):
        """Test that authentication fails with wrong AAD."""
        key = SecureRandom.bytes(32)
        cipher = AEADCipher(key)
        
        plaintext = b"Secret"
        aad = b"Correct AAD"
        wrong_aad = b"Wrong AAD"
        
        ciphertext, nonce = cipher.encrypt(plaintext, associated_data=aad)
        
        with pytest.raises(Exception):  # Should raise InvalidTag or similar
            cipher.decrypt(ciphertext, nonce, associated_data=wrong_aad)
    
    def test_tampering_detection(self):
        """Test that tampering is detected."""
        key = SecureRandom.bytes(32)
        cipher = AEADCipher(key)
        
        plaintext = b"Secret"
        ciphertext, nonce = cipher.encrypt(plaintext)
        
        # Tamper with ciphertext
        tampered = bytearray(ciphertext)
        tampered[0] ^= 1
        tampered = bytes(tampered)
        
        with pytest.raises(Exception):
            cipher.decrypt(tampered, nonce)


class TestSecureRandom:
    """Test secure random generation."""
    
    def test_bytes_length(self):
        """Test that random bytes have correct length."""
        random_bytes = SecureRandom.bytes(32)
        
        assert len(random_bytes) == 32
    
    def test_bytes_different(self):
        """Test that sequential calls produce different values."""
        bytes1 = SecureRandom.bytes(32)
        bytes2 = SecureRandom.bytes(32)
        
        assert bytes1 != bytes2
    
    def test_token(self):
        """Test hex token generation."""
        token = SecureRandom.token(16)
        
        assert len(token) == 32  # 16 bytes = 32 hex chars
    
    def test_nonce(self):
        """Test nonce generation."""
        nonce = SecureRandom.nonce(12)
        
        assert len(nonce) == 12


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
