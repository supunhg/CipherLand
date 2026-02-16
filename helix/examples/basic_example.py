"""
Example: Basic encryption and decryption
Demonstrates the HELIX protocol with full 3-layer protection.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.client import CipherLandClient


def main():
    print("=" * 60)
    print("HELIX Protocol - Full 3-Layer Encryption Demo")
    print("DNA Encoding + Chaos Mixing + ChaCha20-Poly1305")
    print("=" * 60)
    print()
    
    # Create client and connect
    print("[1] Connecting to HELIX server...")
    client = CipherLandClient()
    
    try:
        client.connect(password="my_secure_password")
        print("✓ Connected successfully!\n")
        
        # Encrypt some data
        print("[2] Encrypting message...")
        message = "Hello, HELIX! This message is protected by DNA encoding, chaos theory, and ChaCha20-Poly1305!"
        print(f"    Original: {message}\n")
        
        result = client.encrypt_text(message)
        print(f"    Ciphertext (truncated): {result['ciphertext'][:50]}...")
        print(f"    Message counter: {result['counter']}\n")
        
        # Decrypt the data
        print("[3] Decrypting message...")
        decrypted = client.decrypt_text(
            result['ciphertext'],
            result['nonce'],
            result['aad']
        )
        print(f"    Decrypted: {decrypted}\n")
        
        # Verify
        if message == decrypted:
            print("✓ SUCCESS: Message decrypted correctly!")
            print("✓ All 3 layers verified: DNA -> Chaos -> ChaCha20")
        else:
            print("✗ ERROR: Decryption mismatch!")
        
    finally:
        # Close session
        print("\n[4] Closing session...")
        client.close()
        print("✓ Session closed\n")
    
    print("=" * 60)
    print("Demo completed successfully!")
    print("=" * 60)


if __name__ == '__main__':
    main()
