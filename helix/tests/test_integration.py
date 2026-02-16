"""
Integration Tests
Tests the complete system end-to-end.
"""

import pytest
import time
import threading
from src.dna_crypto import generate_certificate
from src.handshake import HandshakeProtocol
from src.encryption_engine import get_encryption_engine
from src.session_manager import get_session_manager


class TestEndToEnd:
    """End-to-end integration tests."""
    
    @pytest.fixture
    def setup_session(self):
        """Set up a complete handshake session."""
        # Server side
        server_cert = generate_certificate(512)
        server_handshake = HandshakeProtocol(server_cert)
        
        # Client side
        client_cert = generate_certificate(512)
        client_handshake = HandshakeProtocol(client_cert)
        
        # Client Hello
        dna_pub, dna_nonce, raw_pub, client_priv = client_handshake.create_client_hello()
        
        # Server processes and responds
        session = server_handshake.process_client_hello(dna_pub, dna_nonce)
        server_hello = server_handshake.create_server_hello(session)
        
        # Client processes server hello
        client_nonce = client_handshake.dna.decode(dna_nonce.decode())
        server_pub, server_nonce, ecdh_secret = client_handshake.process_server_hello(
            server_hello['server_public_dna'],
            server_hello['server_nonce_dna'],
            server_hello['server_key_exchange'],
            client_nonce,
            client_priv
        )
        
        # Derive session keys
        session_key = server_handshake.derive_session_key(session)
        session.handshake_complete = True
        
        return session
    
    def test_complete_encryption_cycle(self, setup_session):
        """Test complete encryption and decryption cycle."""
        session = setup_session
        engine = get_encryption_engine()
        
        plaintext = b"This is a complete end-to-end test!"
        
        # Encrypt
        result = engine.encrypt(session.session_id, plaintext, use_dna=True, use_chaos=True)
        
        # Decrypt
        decrypted = engine.decrypt(
            session.session_id,
            result['ciphertext'],
            result['nonce'],
            result['aad'],
            use_dna=True,
            use_chaos=True
        )
        
        assert decrypted == plaintext
    
    def test_multiple_messages(self, setup_session):
        """Test encrypting/decrypting multiple messages."""
        session = setup_session
        engine = get_encryption_engine()
        
        messages = [
            b"First message",
            b"Second message",
            b"Third message"
        ]
        
        results = []
        for msg in messages:
            result = engine.encrypt(session.session_id, msg)
            results.append(result)
        
        # Decrypt all
        for original, result in zip(messages, results):
            decrypted = engine.decrypt(
                session.session_id,
                result['ciphertext'],
                result['nonce'],
                result['aad']
            )
            assert decrypted == original
    
    def test_dna_only(self, setup_session):
        """Test with DNA encoding only."""
        session = setup_session
        engine = get_encryption_engine()
        
        plaintext = b"DNA only test"
        
        result = engine.encrypt(session.session_id, plaintext, use_dna=True, use_chaos=False)
        decrypted = engine.decrypt(
            session.session_id,
            result['ciphertext'],
            result['nonce'],
            result['aad'],
            use_dna=True,
            use_chaos=False
        )
        
        assert decrypted == plaintext
    
    def test_chaos_only(self, setup_session):
        """Test with chaos mixing only."""
        session = setup_session
        engine = get_encryption_engine()
        
        plaintext = b"Chaos only test"
        
        result = engine.encrypt(session.session_id, plaintext, use_dna=False, use_chaos=True)
        decrypted = engine.decrypt(
            session.session_id,
            result['ciphertext'],
            result['nonce'],
            result['aad'],
            use_dna=False,
            use_chaos=True
        )
        
        assert decrypted == plaintext
    
    def test_standard_only(self, setup_session):
        """Test with standard crypto only (no DNA/chaos)."""
        session = setup_session
        engine = get_encryption_engine()
        
        plaintext = b"Standard crypto only"
        
        result = engine.encrypt(session.session_id, plaintext, use_dna=False, use_chaos=False)
        decrypted = engine.decrypt(
            session.session_id,
            result['ciphertext'],
            result['nonce'],
            result['aad'],
            use_dna=False,
            use_chaos=False
        )
        
        assert decrypted == plaintext


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
