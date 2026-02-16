"""
VORTEX Encryption Protocol
Variable Obfuscation through Rotation, Transformation, and EXtension

A multi-layer obfuscation encryption system combining:
- Compression (zlib)
- Chaos theory (logistic map)
- DNA encoding
- Byte permutation
- Bitwise rotation
- Multi-stage encoding (Base85, Base64)
"""

import base64
import zlib
import struct
from typing import Tuple

# --- Chaos parameters ---
CHAOS_SEED = 0.1267
R = 3.9  # Logistic map parameter

# --- DNA mapping (2 bits per nucleotide base) ---
BITS_TO_BASE = {(0,0):'A', (0,1):'C', (1,0):'G', (1,1):'T'}
BASE_TO_BITS = {v:k for k,v in BITS_TO_BASE.items()}


class VortexCrypto:
    """
    VORTEX encryption engine - multi-layer transform obfuscation.
    """
    
    def __init__(self, chaos_seed: float = CHAOS_SEED, chaos_r: float = R):
        """
        Initialize VORTEX crypto engine.
        
        Args:
            chaos_seed: Initial seed for chaos generation (0-1)
            chaos_r: Logistic map parameter (typically 3.5-4.0)
        """
        self.chaos_seed = chaos_seed
        self.r = chaos_r
    
    @staticmethod
    def normalize_seed(seed: float) -> float:
        """
        Normalize a seed value to the range (0, 1) for the logistic map.
        
        Args:
            seed: Any float value
            
        Returns:
            Normalized seed in range (0, 1)
        """
        # Take absolute value and get fractional part
        frac = abs(seed) - int(abs(seed))
        # Ensure it's not 0 or 1 (edge cases for logistic map)
        if frac < 0.001:
            frac = 0.1267
        elif frac > 0.999:
            frac = 0.8733
        return frac
    
    def logistic_map(self, x: float) -> float:
        """
        One iteration of the logistic map.
        
        Args:
            x: Current value (should be in 0-1)
            
        Returns:
            Next value from logistic map
        """
        result = self.r * x * (1.0 - x)
        # Ensure result stays in valid range
        if result <= 0 or result >= 1:
            result = 0.1267 + (result % 0.8)  # Wrap back to valid range
        return result
    
    def chaos_bytes(self, seed: float, count: int) -> bytes:
        """
        Generate `count` bytes from the logistic map.
        
        Args:
            seed: Starting seed value
            count: Number of bytes to generate
            
        Returns:
            Generated chaotic byte sequence
        """
        x = self.normalize_seed(seed)
        result = bytearray()
        for _ in range(count):
            x = self.logistic_map(x)
            # Use value directly to produce a byte (already in 0-1 range)
            byte_val = int(x * 256) & 0xFF
            result.append(byte_val)
        return bytes(result)
    
    @staticmethod
    def dna_encode(data: bytes) -> bytes:
        """
        Convert bytes to DNA nucleotide string (as UTF-8 bytes).
        Each nucleotide represents 2 bits: A=00, C=01, G=10, T=11
        
        Args:
            data: Binary data to encode
            
        Returns:
            DNA-encoded data as UTF-8 bytes
        """
        bits = []
        for byte in data:
            for i in range(7, -1, -2):
                high = (byte >> i) & 1
                low = (byte >> (i-1)) & 1 if i > 0 else 0
                bits.append((high, low))
        dna = ''.join(BITS_TO_BASE[p] for p in bits)
        return dna.encode('utf-8')
    
    @staticmethod
    def dna_decode(dna_bytes: bytes) -> bytes:
        """
        Convert DNA UTF-8 bytes back to original bytes.
        
        Args:
            dna_bytes: DNA-encoded data as UTF-8 bytes
            
        Returns:
            Decoded binary data
            
        Raises:
            ValueError: If DNA length is invalid
        """
        dna = dna_bytes.decode('utf-8')
        if len(dna) % 4 != 0:
            raise ValueError("Invalid DNA length - must be multiple of 4")
        out = bytearray()
        for i in range(0, len(dna), 4):
            byte = 0
            for j, base in enumerate(dna[i:i+4]):
                high, low = BASE_TO_BITS[base]
                shift = 6 - 2 * j
                byte |= (high << (shift + 1)) | (low << shift)
            out.append(byte)
        return bytes(out)
    
    def generate_permutation(self, seed: float, length: int) -> list:
        """
        Generate a random permutation of indices [0..length-1].
        
       Args:
            seed: Seed for chaos-based randomness
            length: Length of permutation
            
        Returns:
            List representing permutation
        """
        # Need 8 bytes per index for a 64-bit random value
        rand_bytes = self.chaos_bytes(seed, length * 8)
        pairs = []
        for i in range(length):
            # Convert 8 bytes to a 64-bit integer
            val = struct.unpack('<Q', rand_bytes[i*8:(i+1)*8])[0]
            pairs.append((val, i))
        pairs.sort()  # sort by random value
        return [idx for (_, idx) in pairs]
    
    @staticmethod
    def apply_permutation(data: bytes, perm: list) -> bytes:
        """
        Apply permutation to data.
        
        Args:
            data: Data to permute
            perm: Permutation indices
            
        Returns:
            Permuted data
        """
        return bytes(data[perm[i]] for i in range(len(data)))
    
    @staticmethod
    def inverse_permutation(perm: list) -> list:
        """
        Compute inverse of a permutation.
        
        Args:
            perm: Original permutation
            
        Returns:
            Inverse permutation
        """
        inv = [0] * len(perm)
        for i, p in enumerate(perm):
            inv[p] = i
        return inv
    
    @staticmethod
    def rotate_left(byte: int, n: int) -> int:
        """
        Rotate a byte left by n bits.
        
        Args:
            byte: Byte value (0-255)
            n: Number of bits to rotate
            
        Returns:
            Rotated byte value
        """
        n &= 7  # Ensure n is 0-7
        return ((byte << n) | (byte >> (8 - n))) & 0xFF
    
    @staticmethod
    def rotate_right(byte: int, n: int) -> int:
        """
        Rotate a byte right by n bits.
        
        Args:
            byte: Byte value (0-255)
            n: Number of bits to rotate
            
        Returns:
            Rotated byte value
        """
        n &= 7  # Ensure n is 0-7
        return ((byte >> n) | (byte << (8 - n))) & 0xFF
    
    def encrypt_round(self, data: bytes, round_num: int) -> bytes:
        """
        Apply one encryption round with all transformations.
        
        Transformation order:
        1. Compression (zlib)
        2. XOR with chaos stream A
        3. Byte permutation
        4. Bit rotation (per byte)
        5. DNA encoding
        6. XOR with chaos stream D
        7. Base85 encoding
        8. Base64 encoding
        
        Args:
            data: Data to encrypt
            round_num: Round number (affects chaos seeds)
            
        Returns:
            Encrypted data after one round
        """
        # 1. Compress
        data = zlib.compress(data)
        
        # 2. XOR with chaos stream A
        seed_a = self.chaos_seed + round_num * 1000 + 1
        chaos_a = self.chaos_bytes(seed_a, len(data))
        data = bytes(a ^ b for a, b in zip(data, chaos_a))
        
        # 3. Byte permutation
        seed_b = self.chaos_seed + round_num * 1000 + 2
        perm = self.generate_permutation(seed_b, len(data))
        data = self.apply_permutation(data, perm)
        
        # 4. Rotate each byte
        seed_c = self.chaos_seed + round_num * 1000 + 3
        rotate_amts = self.chaos_bytes(seed_c, len(data))
        data = bytes(self.rotate_left(b, amt) for b, amt in zip(data, rotate_amts))
        
        # 5. DNA encode
        data = self.dna_encode(data)
        
        # 6. XOR with chaos stream D
        seed_d = self.chaos_seed + round_num * 1000 + 4
        chaos_d = self.chaos_bytes(seed_d, len(data))
        data = bytes(a ^ b for a, b in zip(data, chaos_d))
        
        # 7. Base85 encode
        data = base64.a85encode(data)
        
        # 8. Base64 encode
        data = base64.b64encode(data)
        
        return data
    
    def decrypt_round(self, data: bytes, round_num: int) -> bytes:
        """
        Reverse one encryption round.
        
        Args:
            data: Data to decrypt
            round_num: Round number (must match encryption)
            
        Returns:
            Decrypted data after reversing one round
        """
        # 8 reverse: Base64 decode
        data = base64.b64decode(data)
        
        # 7 reverse: Base85 decode
        data = base64.a85decode(data)
        
        # 6 reverse: XOR with chaos stream D
        seed_d = self.chaos_seed + round_num * 1000 + 4
        chaos_d = self.chaos_bytes(seed_d, len(data))
        data = bytes(a ^ b for a, b in zip(data, chaos_d))
        
        # 5 reverse: DNA decode
        data = self.dna_decode(data)
        
        # 4 reverse: Rotate right (reverse rotation)
        seed_c = self.chaos_seed + round_num * 1000 + 3
        rotate_amts = self.chaos_bytes(seed_c, len(data))
        data = bytes(self.rotate_right(b, amt) for b, amt in zip(data, rotate_amts))
        
        # 3 reverse: Inverse permutation
        seed_b = self.chaos_seed + round_num * 1000 + 2
        perm = self.generate_permutation(seed_b, len(data))
        inv_perm = self.inverse_permutation(perm)
        data = self.apply_permutation(data, inv_perm)
        
        # 2 reverse: XOR with chaos stream A
        seed_a = self.chaos_seed + round_num * 1000 + 1
        chaos_a = self.chaos_bytes(seed_a, len(data))
        data = bytes(a ^ b for a, b in zip(data, chaos_a))
        
        # 1 reverse: Decompress
        data = zlib.decompress(data)
        
        return data
    
    def encrypt(self, plaintext: str, rounds: int = 3) -> str:
        """
        Encrypt plaintext with multiple rounds.
        
        Args:
            plaintext: Text to encrypt
            rounds: Number of encryption rounds (default: 3)
            
        Returns:
            Base64-encoded ciphertext string
        """
        data = plaintext.encode('utf-8')
        for r in range(rounds):
            data = self.encrypt_round(data, r)
        return data.decode('utf-8')
    
    def decrypt(self, ciphertext: str, rounds: int = 3) -> str:
        """
        Decrypt ciphertext with multiple rounds.
        
        Args:
            ciphertext: Base64-encoded ciphertext
            rounds: Number of rounds (must match encryption)
            
        Returns:
            Decrypted plaintext
            
        Raises:
            Exception: If decryption fails
        """
        data = ciphertext.encode('utf-8')
        for r in reversed(range(rounds)):
            data = self.decrypt_round(data, r)
        return data.decode('utf-8')


# Convenience functions
def encrypt(plaintext: str, rounds: int = 3) -> str:
    """Encrypt text using VORTEX with default parameters."""
    vortex = VortexCrypto()
    return vortex.encrypt(plaintext, rounds)


def decrypt(ciphertext: str, rounds: int = 3) -> str:
    """Decrypt text using VORTEX with default parameters."""
    vortex = VortexCrypto()
    return vortex.decrypt(ciphertext, rounds)
