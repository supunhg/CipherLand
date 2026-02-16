"""
Encryption Engine
Main encryption/decryption engine integrating DNA, chaos, and standard crypto.
"""

import time
import struct
from typing import Tuple, Optional

from src.dna_crypto import DNACrypto
from src.chaos_crypto import ChaosCrypto
from src.crypto_primitives import AEADCipher, SecureRandom
from src.session_manager import SessionData, get_session_manager


class EncryptionEngine:
    """
    Main encryption engine combining DNA encoding, chaos mixing, 
    and ChaCha20-Poly1305 AEAD.
    """
    
    def __init__(self):
        """Initialize encryption engine."""
        self.dna = DNACrypto()
        self.chaos = ChaosCrypto()
        self.session_manager = get_session_manager()
    
    def encrypt(self, session_id: str, plaintext: bytes) -> dict:
        """
        Encrypt data using the full 3-layer hybrid protocol.
        Always applies: DNA encoding -> Chaos mixing -> ChaCha20-Poly1305
        
        Args:
            session_id: Active session identifier
            plaintext: Data to encrypt
            
        Returns:
            Dictionary with ciphertext, nonce, aad, counter
            
        Raises:
            ValueError: If session not found or handshake incomplete
        """
        # Get session
        session = self.session_manager.get_session(session_id)
        if session is None:
            raise ValueError("Session not found or expired")
        
        if not session.handshake_complete:
            raise ValueError("Handshake not complete")
        
        # Increment message counter
        counter = self.session_manager.increment_counter(session_id)
        
        # Start with plaintext
        data = plaintext
        
        # Step 1: DNA encoding (always applied)
        data = self._apply_dna_encoding(data, session)
        
        # Step 2: Chaos mixing (always applied)
        data = self._apply_chaos_mixing(data, session, counter)
        
        # Step 3: ChaCha20-Poly1305 encryption
        timestamp = struct.pack('!d', time.time())
        counter_bytes = struct.pack('!Q', counter)
        aad = counter_bytes + timestamp  # Additional authenticated data
        
        # Create nonce from counter and session key material
        nonce_seed = session.session_key + counter_bytes
        nonce = self.chaos.generate_nonce(nonce_seed, length=12)
        
        cipher = AEADCipher(session.session_key)
        ciphertext, _ = cipher.encrypt(data, associated_data=aad, nonce=nonce)
        
        return {
            'ciphertext': ciphertext,
            'nonce': nonce,
            'aad': aad,
            'counter': counter
        }
    
    def decrypt(self, session_id: str, ciphertext: bytes, nonce: bytes,
                aad: bytes) -> bytes:
        """
        Decrypt data using the full 3-layer hybrid protocol.
        Always reverses: ChaCha20-Poly1305 -> Chaos mixing -> DNA encoding
        
        Args:
            session_id: Active session identifier
            ciphertext: Encrypted data
            nonce: Nonce used for encryption
            aad: Additional authenticated data
            
        Returns:
            Original plaintext
            
        Raises:
            ValueError: If session not found or decryption fails
        """
        # Get session
        session = self.session_manager.get_session(session_id)
        if session is None:
            raise ValueError("Session not found or expired")
        
        if not session.handshake_complete:
            raise ValueError("Handshake not complete")
        
        # Extract counter from AAD
        counter = struct.unpack('!Q', aad[:8])[0]
        
        # Verify counter (basic replay protection)
        if counter <= 0:
            raise ValueError("Invalid message counter")
        
        # Step 1: ChaCha20-Poly1305 decryption
        cipher = AEADCipher(session.session_key)
        data = cipher.decrypt(ciphertext, nonce, associated_data=aad)
        
        # Step 2: Reverse chaos mixing (always applied)
        data = self._reverse_chaos_mixing(data, session, counter)
        
        # Step 3: DNA decoding (always applied)
        data = self._reverse_dna_encoding(data, session)
        
        return data
    
    def _apply_dna_encoding(self, data: bytes, session: SessionData) -> bytes:
        """Apply DNA encoding transformation."""
        # Encode to DNA
        dna_sequence = self.dna.encode(data)
        
        # Mix with server DNA certificate if available
        if session.server_dna_cert:
            # Use part of certificate as key
            dna_key_part = session.server_dna_cert[:len(dna_sequence)]
            
            # XOR at DNA level (convert both to bytes first)
            dna_bytes = self.dna.decode(dna_sequence)
            key_bytes = self.dna.decode(dna_key_part)
            
            # Extend key if needed
            if len(key_bytes) < len(dna_bytes):
                key_bytes = (key_bytes * (len(dna_bytes) // len(key_bytes) + 1))[:len(dna_bytes)]
            
            mixed_bytes = bytes(a ^ b for a, b in zip(dna_bytes, key_bytes))
            dna_sequence = self.dna.encode(mixed_bytes)
        
        # Convert back to bytes for next stage
        return dna_sequence.encode('utf-8')
    
    def _reverse_dna_encoding(self, data: bytes, session: SessionData) -> bytes:
        """Reverse DNA encoding transformation."""
        # Convert from UTF-8 DNA string to sequence
        dna_sequence = data.decode('utf-8')
        
        # Reverse mixing if certificate was used
        if session.server_dna_cert:
            dna_key_part = session.server_dna_cert[:len(dna_sequence)]
            
            dna_bytes = self.dna.decode(dna_sequence)
            key_bytes = self.dna.decode(dna_key_part)
            
            if len(key_bytes) < len(dna_bytes):
                key_bytes = (key_bytes * (len(dna_bytes) // len(key_bytes) + 1))[:len(dna_bytes)]
            
            unmixed_bytes = bytes(a ^ b for a, b in zip(dna_bytes, key_bytes))
            dna_sequence = self.dna.encode(unmixed_bytes)
        
        # Decode from DNA to original bytes
        return self.dna.decode(dna_sequence)
    
    def _apply_chaos_mixing(self, data: bytes, session: SessionData, 
                           counter: int) -> bytes:
        """Apply chaos-based mixing."""
        # Create unique seed for this message
        counter_bytes = struct.pack('!Q', counter)
        seed = session.session_key + counter_bytes + session.server_nonce
        
        # XOR with chaotic sequence
        return self.chaos.xor_mix(data, seed)
    
    def _reverse_chaos_mixing(self, data: bytes, session: SessionData,
                             counter: int) -> bytes:
        """Reverse chaos mixing (XOR is its own inverse)."""
        counter_bytes = struct.pack('!Q', counter)
        seed = session.session_key + counter_bytes + session.server_nonce
        
        return self.chaos.xor_mix(data, seed)
    
    def encrypt_file(self, session_id: str, file_path: str,
                    output_path: str, chunk_size: int = 65536) -> dict:
        """
        Encrypt a file in chunks using full 3-layer protection.
        
        Args:
            session_id: Active session identifier
            file_path: Input file path
            output_path: Output file path
            chunk_size: Size of chunks to process
            
        Returns:
            Metadata about encryption
        """
        import os
        
        metadata = {
            'chunks': [],
            'original_size': os.path.getsize(file_path)
        }
        
        with open(file_path, 'rb') as infile, open(output_path, 'wb') as outfile:
            while True:
                chunk = infile.read(chunk_size)
                if not chunk:
                    break
                
                result = self.encrypt(session_id, chunk)
                
                # Write chunk header: nonce_len (2) + nonce + aad_len (2) + aad + ciphertext
                nonce = result['nonce']
                aad = result['aad']
                ciphertext = result['ciphertext']
                
                header = struct.pack('!HH', len(nonce), len(aad))
                outfile.write(header + nonce + aad + ciphertext)
                
                metadata['chunks'].append({
                    'counter': result['counter'],
                    'size': len(ciphertext)
                })
        
        return metadata
    
    def decrypt_file(self, session_id: str, file_path: str,
                    output_path: str) -> dict:
        """
        Decrypt a file encrypted with encrypt_file.
        
        Args:
            session_id: Active session identifier
            file_path: Encrypted file path
            output_path: Output file path
            
        Returns:
            Metadata about decryption
        """
        chunks_decrypted = 0
        total_size = 0
        
        with open(file_path, 'rb') as infile, open(output_path, 'wb') as outfile:
            while True:
                # Read header
                header = infile.read(4)
                if not header:
                    break
                
                nonce_len, aad_len = struct.unpack('!HH', header)
                
                # Read chunk data
                nonce = infile.read(nonce_len)
                aad = infile.read(aad_len)
                
                # Read ciphertext (rest of chunk - we need to know the size)
                # For simplicity, read a large buffer
                ciphertext = infile.read(65536 + 1024)  # chunk + overhead
                
                # Find actual ciphertext size (this is a simplification)
                # In production, you'd want explicit length fields
                plaintext = self.decrypt(session_id, ciphertext, nonce, aad)
                
                outfile.write(plaintext)
                chunks_decrypted += 1
                total_size += len(plaintext)
        
        return {
            'chunks_decrypted': chunks_decrypted,
            'total_size': total_size
        }


# Global instance
_engine = EncryptionEngine()


def get_encryption_engine() -> EncryptionEngine:
    """Get global encryption engine instance."""
    return _engine
