"""
Unit Tests for DNA Cryptography Module
"""

import pytest
from src.dna_crypto import DNACrypto, encode_to_dna, decode_from_dna


class TestDNACrypto:
    """Test DNA encoding and operations."""
    
    def test_encode_decode_roundtrip(self):
        """Test that encoding and decoding are inverses."""
        test_data = b"Hello, World!"
        
        dna = DNACrypto.encode(test_data)
        decoded = DNACrypto.decode(dna)
        
        assert decoded == test_data
    
    def test_encode_produces_valid_dna(self):
        """Test that encoding produces only valid DNA bases."""
        test_data = b"Test data 12345"
        
        dna = DNACrypto.encode(test_data)
        
        # Check all characters are valid DNA bases
        assert all(base in 'ACGT' for base in dna)
    
    def test_complement(self):
        """Test DNA complement operation."""
        dna = "ACGT"
        complement = DNACrypto.complement(dna)
        
        assert complement == "TGCA"
    
    def test_reverse_complement(self):
        """Test reverse complement operation."""
        dna = "ACGT"
        rev_comp = DNACrypto.reverse_complement(dna)
        
        assert rev_comp == "ACGT"  # ACGT -> TGCA (complement) -> ACGT (reverse)
    
    def test_xor_mix_reversible(self):
        """Test that XOR mixing is reversible."""
        data = b"Secret message"
        dna_key = "ACGTACGTACGTACGT"
        
        mixed = DNACrypto.xor_mix(data, dna_key)
        unmixed = DNACrypto.xor_mix(mixed, dna_key)
        
        assert unmixed == data
    
    def test_generate_certificate(self):
        """Test DNA certificate generation."""
        cert = DNACrypto.generate_dna_certificate(length=256)
        
        assert len(cert) == 256
        assert all(base in 'ACGT' for base in cert)
    
    def test_empty_data(self):
        """Test encoding empty data."""
        dna = DNACrypto.encode(b"")
        decoded = DNACrypto.decode(dna)
        
        assert decoded == b""
    
    def test_large_data(self):
        """Test with larger data."""
        import os
        test_data = os.urandom(1024)
        
        dna = DNACrypto.encode(test_data)
        decoded = DNACrypto.decode(dna)
        
        assert decoded == test_data


class TestConvenienceFunctions:
    """Test convenience wrapper functions."""
    
    def test_encode_to_dna(self):
        """Test encode_to_dna function."""
        data = b"Test"
        dna = encode_to_dna(data)
        
        assert all(base in 'ACGT' for base in dna)
    
    def test_decode_from_dna(self):
        """Test decode_from_dna function."""
        dna = "ACGTACGT"
        data = decode_from_dna(dna)
        
        assert isinstance(data, bytes)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
