"""
VORTEX Protocol Tests
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vortex_crypto import VortexCrypto
import pytest


class TestVortexCrypto:
    
    def test_basic_encryption_decryption(self):
        """Test basic encrypt/decrypt cycle."""
        vortex = VortexCrypto()
        plaintext = "Hello, World!"
        
        ciphertext = vortex.encrypt(plaintext)
        decrypted = vortex.decrypt(ciphertext)
        
        assert decrypted == plaintext
    
    def test_multiple_rounds(self):
        """Test with different round counts."""
        vortex = VortexCrypto()
        plaintext = "Testing multiple rounds"
        
        for rounds in [1, 2, 3, 5]:
            ciphertext = vortex.encrypt(plaintext, rounds=rounds)
            decrypted = vortex.decrypt(ciphertext, rounds=rounds)
            assert decrypted == plaintext, f"Failed with {rounds} rounds"
    
    def test_empty_string(self):
        """Test encryption of empty string."""
        vortex = VortexCrypto()
        plaintext = ""
        
        ciphertext = vortex.encrypt(plaintext)
        decrypted = vortex.decrypt(ciphertext)
        
        assert decrypted == plaintext
    
    def test_long_text(self):
        """Test with longer text."""
        vortex = VortexCrypto()
        plaintext = "A" * 1000  # 1KB of 'A's (reduced for performance)
        
        ciphertext = vortex.encrypt(plaintext, rounds=2)
        decrypted = vortex.decrypt(ciphertext, rounds=2)
        
        assert decrypted == plaintext
    
    def test_special_characters(self):
        """Test with special characters and unicode."""
        vortex = VortexCrypto()
        plaintext = "Special chars: !@#$%^&*()_+ 🔐🧬🌀 中文 العربية"
        
        ciphertext = vortex.encrypt(plaintext)
        decrypted = vortex.decrypt(ciphertext)
        
        assert decrypted == plaintext
    
    def test_dna_encoding(self):
        """Test DNA encoding/decoding."""
        vortex = VortexCrypto()
        data = b"Test data"
        
        encoded = vortex.dna_encode(data)
        decoded = vortex.dna_decode(encoded)
        
        assert decoded == data
    
    def test_permutation(self):
        """Test permutation generation and application."""
        vortex = VortexCrypto()
        data = bytes(range(100))
        
        perm = vortex.generate_permutation(0.5, len(data))
        permuted = vortex.apply_permutation(data, perm)
        
        inv_perm = vortex.inverse_permutation(perm)
        restored = vortex.apply_permutation(permuted, inv_perm)
        
        assert restored == data
    
    def test_rotation(self):
        """Test byte rotation."""
        vortex = VortexCrypto()
        
        # Test left rotation
        byte = 0b10110001
        rotated = vortex.rotate_left(byte, 3)
        restored = vortex.rotate_right(rotated, 3)
        
        assert restored == byte
    
    def test_chaos_bytes_deterministic(self):
        """Test that chaos bytes are deterministic."""
        vortex = VortexCrypto()
        
        bytes1 = vortex.chaos_bytes(0.5, 100)
        bytes2 = vortex.chaos_bytes(0.5, 100)
        
        assert bytes1 == bytes2
    
    def test_different_seeds(self):
        """Test that different seeds produce different results."""
        plaintext = "Same plaintext"
        
        vortex1 = VortexCrypto(chaos_seed=0.1)
        vortex2 = VortexCrypto(chaos_seed=0.9)
        
        cipher1 = vortex1.encrypt(plaintext)
        cipher2 = vortex2.encrypt(plaintext)
        
        assert cipher1 != cipher2
    
    def test_wrong_rounds_fails(self):
        """Test that using wrong round count fails decryption."""
        vortex = VortexCrypto()
        plaintext = "Test message"
        
        ciphertext = vortex.encrypt(plaintext, rounds=3)
        
        # Trying to decrypt with different rounds should fail
        with pytest.raises(Exception):
            vortex.decrypt(ciphertext, rounds=2)


def run_manual_tests():
    """Run tests without pytest for manual verification."""
    print("Running VORTEX tests...")
    test = TestVortexCrypto()
    
    tests = [
        ("Basic encryption/decryption", test.test_basic_encryption_decryption),
        ("Multiple rounds", test.test_multiple_rounds),
        ("Empty string", test.test_empty_string),
        ("Long text", test.test_long_text),
        ("Special characters", test.test_special_characters),
        ("DNA encoding", test.test_dna_encoding),
        ("Permutation", test.test_permutation),
        ("Rotation", test.test_rotation),
        ("Chaos determinism", test.test_chaos_bytes_deterministic),
        ("Different seeds", test.test_different_seeds),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            test_func()
            print(f"✓ {name}")
            passed += 1
        except Exception as e:
            print(f"✗ {name}: {e}")
            failed += 1
    
    print(f"\nResults: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == '__main__':
    success = run_manual_tests()
    sys.exit(0 if success else 1)
