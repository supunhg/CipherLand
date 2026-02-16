"""
Example: Multiple messages in a session
Shows how message counters work and session persistence.
"""

import sys
import os
import time

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.client import CipherLandClient


def main():
    print("=" * 60)
    print("Multiple Messages Example")
    print("=" * 60)
    
    client = CipherLandClient()
    
    try:
        # Connect
        print("\n[*] Establishing secure session...")
        client.connect()
        
        # Send multiple messages
        messages = [
            "First message",
            "Second message with more data",
            "Third message: The quick brown fox jumps over the lazy dog",
            "Fourth message: 1234567890",
            "Fifth and final message!"
        ]
        
        encrypted_messages = []
        
        print("\n[*] Encrypting multiple messages...\n")
        for i, msg in enumerate(messages, 1):
            result = client.encrypt_text(msg)
            encrypted_messages.append(result)
            print(f"    Message {i} encrypted (counter: {result['counter']})")
            time.sleep(0.1)  # Small delay
        
        print("\n[*] Decrypting all messages...\n")
        for i, (original, encrypted) in enumerate(zip(messages, encrypted_messages), 1):
            decrypted = client.decrypt_text(
                encrypted['ciphertext'],
                encrypted['nonce'],
                encrypted['aad']
            )
            
            match = "✓" if original == decrypted else "✗"
            print(f"    {match} Message {i}: {decrypted}")
        
        print("\n[*] All messages successfully encrypted and decrypted!")
        
    finally:
        client.close()
        print("\n[*] Session closed")


if __name__ == '__main__':
    main()
