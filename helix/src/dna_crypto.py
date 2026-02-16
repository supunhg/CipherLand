"""
DNA Cryptography Module
Implements DNA encoding, decoding, and operations for the CipherLand protocol.
"""

import secrets
from typing import Tuple


class DNACrypto:
    """DNA-based encoding and cryptographic operations."""
    
    # DNA binary mapping: 2 bits per nucleotide
    ENCODE_MAP = {
        '00': 'A',
        '01': 'C',
        '10': 'G',
        '11': 'T'
    }
    
    DECODE_MAP = {
        'A': '00',
        'C': '01',
        'G': '10',
        'T': '11'
    }
    
    COMPLEMENT_MAP = {
        'A': 'T',
        'T': 'A',
        'C': 'G',
        'G': 'C'
    }
    
    @staticmethod
    def bytes_to_binary(data: bytes) -> str:
        """Convert bytes to binary string."""
        return ''.join(format(byte, '08b') for byte in data)
    
    @staticmethod
    def binary_to_bytes(binary: str) -> bytes:
        """Convert binary string to bytes."""
        # Pad to multiple of 8
        padding = (8 - len(binary) % 8) % 8
        binary = binary + '0' * padding
        
        return bytes(int(binary[i:i+8], 2) for i in range(0, len(binary), 8))
    
    @classmethod
    def encode(cls, data: bytes) -> str:
        """
        Encode bytes to DNA sequence.
        
        Args:
            data: Binary data to encode
            
        Returns:
            DNA sequence string (A, C, G, T)
        """
        binary = cls.bytes_to_binary(data)
        
        # Pad to multiple of 2
        if len(binary) % 2:
            binary += '0'
        
        dna = ''.join(cls.ENCODE_MAP[binary[i:i+2]] for i in range(0, len(binary), 2))
        return dna
    
    @classmethod
    def decode(cls, dna: str) -> bytes:
        """
        Decode DNA sequence to bytes.
        
        Args:
            dna: DNA sequence string
            
        Returns:
            Original binary data
        """
        binary = ''.join(cls.DECODE_MAP[base] for base in dna.upper())
        return cls.binary_to_bytes(binary)
    
    @classmethod
    def complement(cls, dna: str) -> str:
        """
        Generate complementary DNA strand.
        
        Args:
            dna: DNA sequence
            
        Returns:
            Complementary DNA sequence
        """
        return ''.join(cls.COMPLEMENT_MAP[base] for base in dna.upper())
    
    @classmethod
    def reverse_complement(cls, dna: str) -> str:
        """Generate reverse complement (DNA reverse operation)."""
        return cls.complement(dna)[::-1]
    
    @classmethod
    def xor_mix(cls, data: bytes, dna_key: str) -> bytes:
        """
        Mix data with DNA key using XOR.
        
        Args:
            data: Data to mix
            dna_key: DNA sequence to use as key
            
        Returns:
            Mixed data
        """
        # Convert DNA key to bytes
        key_bytes = cls.decode(dna_key)
        
        # Extend key to match data length
        extended_key = (key_bytes * (len(data) // len(key_bytes) + 1))[:len(data)]
        
        # XOR operation
        return bytes(a ^ b for a, b in zip(data, extended_key))
    
    @classmethod
    def generate_dna_certificate(cls, length: int = 256) -> str:
        """
        Generate a random DNA certificate.
        
        Args:
            length: Length of DNA sequence (nucleotides)
            
        Returns:
            Random DNA sequence
        """
        bases = ['A', 'C', 'G', 'T']
        return ''.join(secrets.choice(bases) for _ in range(length))
    
    @classmethod
    def dna_hash(cls, dna: str, salt: bytes = b'') -> str:
        """
        Create a DNA-based hash using complement and scrambling.
        
        Args:
            dna: Input DNA sequence
            salt: Optional salt bytes
            
        Returns:
            Hashed DNA sequence
        """
        # Convert to bytes, add salt, re-encode
        data = cls.decode(dna)
        salted = data + salt
        
        # Multiple transformations
        temp = cls.encode(salted)
        temp = cls.complement(temp)
        temp_bytes = cls.decode(temp)
        
        # Scramble using XOR with reverse
        scrambled = bytes(a ^ b for a, b in zip(temp_bytes, temp_bytes[::-1]))
        
        return cls.encode(scrambled)


# Convenience functions
def encode_to_dna(data: bytes) -> str:
    """Encode bytes to DNA sequence."""
    return DNACrypto.encode(data)


def decode_from_dna(dna: str) -> bytes:
    """Decode DNA sequence to bytes."""
    return DNACrypto.decode(dna)


def generate_certificate(length: int = 256) -> str:
    """Generate a DNA certificate."""
    return DNACrypto.generate_dna_certificate(length)
