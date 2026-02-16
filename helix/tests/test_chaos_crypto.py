"""
Unit Tests for Chaos Cryptography Module
"""

import pytest
from src.chaos_crypto import ChaosCrypto, chaos_mix, generate_chaotic_nonce


class TestChaosCrypto:
    """Test chaos-based cryptographic operations."""
    
    def test_logistic_map_deterministic(self):
        """Test that logistic map is deterministic."""
        chaos = ChaosCrypto()
        
        from decimal import Decimal
        x0 = Decimal('0.5')
        
        x1_first = chaos.logistic_map(x0)
        x1_second = chaos.logistic_map(x0)
        
        assert x1_first == x1_second
    
    def test_generate_sequence_deterministic(self):
        """Test that sequence generation is deterministic."""
        chaos = ChaosCrypto()
        
        seed = b"test_seed_12345"
        
        seq1 = chaos.generate_sequence(seed, 100)
        seq2 = chaos.generate_sequence(seed, 100)
        
        assert seq1 == seq2
    
    def test_generate_sequence_different_seeds(self):
        """Test that different seeds produce different sequences."""
        chaos = ChaosCrypto()
        
        seq1 = chaos.generate_sequence(b"seed1", 100)
        seq2 = chaos.generate_sequence(b"seed2", 100)
        
        assert seq1 != seq2
    
    def test_xor_mix_reversible(self):
        """Test that XOR mixing is reversible."""
        chaos = ChaosCrypto()
        
        data = b"Important data to protect"
        seed = b"mixing_seed"
        
        mixed = chaos.xor_mix(data, seed)
        unmixed = chaos.xor_mix(mixed, seed)
        
        assert unmixed == data
    
    def test_generate_nonce(self):
        """Test chaotic nonce generation."""
        chaos = ChaosCrypto()
        
        seed = b"nonce_seed"
        nonce = chaos.generate_nonce(seed, length=16)
        
        assert len(nonce) == 16
        assert isinstance(nonce, bytes)
    
    def test_permute_bytes_reversible(self):
        """Test that permutation is reversible."""
        chaos = ChaosCrypto()
        
        data = b"Data to permute with chaos"
        seed = b"permutation_seed"
        
        permuted = chaos.permute_bytes(data, seed)
        restored = chaos.inverse_permute_bytes(permuted, seed)
        
        assert restored == data
    
    def test_permute_changes_data(self):
        """Test that permutation actually changes the data."""
        chaos = ChaosCrypto()
        
        data = b"0123456789ABCDEF"
        seed = b"seed"
        
        permuted = chaos.permute_bytes(data, seed)
        
        # Should be different (very unlikely to be same)
        assert permuted != data
        # But same length
        assert len(permuted) == len(data)
    
    def test_parameter_validation(self):
        """Test that invalid parameters raise errors."""
        with pytest.raises(ValueError):
            ChaosCrypto(r=2.0)  # Too low
        
        with pytest.raises(ValueError):
            ChaosCrypto(r=5.0)  # Too high


class TestConvenienceFunctions:
    """Test convenience functions."""
    
    def test_chaos_mix(self):
        """Test chaos_mix convenience function."""
        data = b"Test data"
        seed = b"seed"
        
        mixed = chaos_mix(data, seed)
        unmixed = chaos_mix(mixed, seed)
        
        assert unmixed == data
    
    def test_generate_chaotic_nonce(self):
        """Test generate_chaotic_nonce function."""
        nonce = generate_chaotic_nonce(b"seed", length=12)
        
        assert len(nonce) == 12


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
