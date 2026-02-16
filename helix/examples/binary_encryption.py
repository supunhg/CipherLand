"""
Example: Binary data encryption
Demonstrates encrypting binary files and data.
"""

import sys
import os
import hashlib

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.client import CipherLandClient


def main():
    print("=" * 60)
    print("Binary Data Encryption Example")
    print("=" * 60)
    
    client = CipherLandClient()
    
    try:
        # Connect
        print("\n[1] Establishing session...")
        client.connect(password="binary_test")
        
        # Create some binary data
        print("\n[2] Creating test binary data...")
        test_data = os.urandom(1024)  # 1KB of random data
        original_hash = hashlib.sha256(test_data).hexdigest()
        print(f"    Size: {len(test_data)} bytes")
        print(f"    SHA256: {original_hash}")
        
        # Encrypt
        print("\n[3] Encrypting binary data...")
        result = client.encrypt(test_data)
        print(f"    Encrypted size: {len(result['ciphertext'])} characters (base64)")
        
        # Decrypt
        print("\n[4] Decrypting binary data...")
        decrypted_data = client.decrypt(
            result['ciphertext'],
            result['nonce'],
            result['aad']
        )
        decrypted_hash = hashlib.sha256(decrypted_data).hexdigest()
        print(f"    Decrypted size: {len(decrypted_data)} bytes")
        print(f"    SHA256: {decrypted_hash}")
        
        # Verify
        print("\n[5] Verification...")
        if test_data == decrypted_data:
            print("    ✓ Binary data perfectly preserved!")
        else:
            print("    ✗ ERROR: Data corruption detected!")
        
        if original_hash == decrypted_hash:
            print("    ✓ Hash verification passed!")
        else:
            print("    ✗ ERROR: Hash mismatch!")
        
    finally:
        client.close()
        print("\n[*] Session closed")


if __name__ == '__main__':
    main()
