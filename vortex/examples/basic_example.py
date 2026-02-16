"""
VORTEX Basic Example
Demonstrates simple encryption and decryption.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vortex_crypto import VortexCrypto


def main():
    print("=" * 70)
    print("VORTEX Protocol - Multi-Layer Obfuscation Demo")
    print("Compression + Chaos + DNA + Permutation + Rotation + Encoding")
    print("=" * 70)
    print()
    
    # Create VORTEX instance
    vortex = VortexCrypto()
    
    # Test message
    message = "This is a secret message protected by VORTEX multi-layer obfuscation!"
    print(f"[1] Original Message:")
    print(f"    {message}")
    print()
    
    # Encrypt with 3 rounds (default)
    print(f"[2] Encrypting with 3 rounds...")
    ciphertext = vortex.encrypt(message, rounds=3)
    print(f"    Ciphertext length: {len(ciphertext)} characters")
    print(f"    Ciphertext (first 100 chars): {ciphertext[:100]}...")
    print()
    
    # Decrypt
    print(f"[3] Decrypting...")
    decrypted = vortex.decrypt(ciphertext, rounds=3)
    print(f"    Decrypted: {decrypted}")
    print()
    
    # Verify
    if message == decrypted:
        print("✓ SUCCESS: Message encrypted and decrypted correctly!")
        print("✓ All transformation layers applied successfully")
    else:
        print("✗ ERROR: Decryption mismatch!")
    
    print()
    
    # Test with different round counts
    print("[4] Testing with different round counts:")
    for rounds in [1, 2, 3, 5]:
        cipher = vortex.encrypt(message, rounds=rounds)
        recovered = vortex.decrypt(cipher, rounds=rounds)
        status = "✓" if recovered == message else "✗"
        print(f"    {status} {rounds} rounds - Ciphertext length: {len(cipher)}")
    
    print()
    print("=" * 70)
    print("Demo completed!")
    print("=" * 70)


if __name__ == '__main__':
    main()
