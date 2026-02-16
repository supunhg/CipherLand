"""
Chaos Theory Module
Implements chaotic map-based operations for the CipherLand protocol.
Uses the logistic map for generating pseudo-random sequences.
"""

import struct
from decimal import Decimal, getcontext
from typing import List
import hashlib


# Set precision for deterministic chaos generation
getcontext().prec = 50


class ChaosCrypto:
    """Chaos-based cryptographic operations using the logistic map."""
    
    # Chaotic parameter (r) - must be in [3.57, 4] for chaos
    DEFAULT_R = 3.99
    
    def __init__(self, r: float = DEFAULT_R):
        """
        Initialize chaos crypto with parameter r.
        
        Args:
            r: Logistic map parameter (3.57 <= r <= 4.0)
        """
        if not 3.57 <= r <= 4.0:
            raise ValueError("Parameter r must be in range [3.57, 4.0] for chaotic behavior")
        self.r = Decimal(str(r))
    
    def logistic_map(self, x: Decimal) -> Decimal:
        """
        Logistic map iteration: x_{n+1} = r * x_n * (1 - x_n)
        
        Args:
            x: Current value (0 < x < 1)
            
        Returns:
            Next value in sequence
        """
        return self.r * x * (Decimal('1') - x)
    
    def seed_from_bytes(self, seed_bytes: bytes) -> Decimal:
        """
        Convert bytes to a seed value between 0 and 1.
        
        Args:
            seed_bytes: Seed material
            
        Returns:
            Decimal value in (0, 1)
        """
        # Hash to get consistent length
        hash_val = hashlib.sha256(seed_bytes).digest()
        
        # Convert to integer then to decimal (0, 1)
        int_val = int.from_bytes(hash_val[:8], 'big')
        max_val = 2**64
        
        # Ensure not exactly 0 or 1 (unstable points)
        decimal_val = Decimal(int_val) / Decimal(max_val)
        
        # Keep in safe range (0.1, 0.9)
        return Decimal('0.1') + decimal_val * Decimal('0.8')
    
    def generate_sequence(self, seed: bytes, length: int, iterations_per_byte: int = 10) -> bytes:
        """
        Generate a chaotic byte sequence.
        
        Args:
            seed: Seed bytes for initialization
            length: Number of bytes to generate
            iterations_per_byte: How many iterations to skip between bytes
            
        Returns:
            Chaotic byte sequence
        """
        x = self.seed_from_bytes(seed)
        result = bytearray()
        
        for _ in range(length):
            # Iterate the map several times
            for _ in range(iterations_per_byte):
                x = self.logistic_map(x)
            
            # Convert to byte (use fractional part)
            byte_val = int((x * Decimal('256')) % Decimal('256'))
            result.append(byte_val)
        
        return bytes(result)
    
    def xor_mix(self, data: bytes, seed: bytes) -> bytes:
        """
        XOR data with chaotic sequence.
        
        Args:
            data: Data to mix
            seed: Seed for chaotic sequence
            
        Returns:
            Mixed data
        """
        chaos_sequence = self.generate_sequence(seed, len(data))
        return bytes(a ^ b for a, b in zip(data, chaos_sequence))
    
    def generate_nonce(self, seed: bytes, length: int = 16) -> bytes:
        """
        Generate a chaotic nonce.
        
        Args:
            seed: Seed material (should include timestamp)
            length: Nonce length in bytes
            
        Returns:
            Chaotic nonce
        """
        return self.generate_sequence(seed, length, iterations_per_byte=20)
    
    def generate_float_sequence(self, seed: bytes, count: int) -> List[float]:
        """
        Generate a sequence of chaotic float values.
        
        Args:
            seed: Seed bytes
            count: Number of floats to generate
            
        Returns:
            List of float values in (0, 1)
        """
        x = self.seed_from_bytes(seed)
        sequence = []
        
        for _ in range(count):
            x = self.logistic_map(x)
            sequence.append(float(x))
        
        return sequence
    
    def permute_bytes(self, data: bytes, seed: bytes) -> bytes:
        """
        Permute bytes using chaotic sequence.
        
        Args:
            data: Data to permute
            seed: Seed for permutation
            
        Returns:
            Permuted data
        """
        if len(data) == 0:
            return data
        
        data_list = list(data)
        n = len(data_list)
        
        # Generate chaotic indices
        chaos_floats = self.generate_float_sequence(seed, n)
        
        # Fisher-Yates shuffle with chaotic random
        for i in range(n - 1, 0, -1):
            j = int(chaos_floats[i] * (i + 1))
            data_list[i], data_list[j] = data_list[j], data_list[i]
        
        return bytes(data_list)
    
    def inverse_permute_bytes(self, data: bytes, seed: bytes) -> bytes:
        """
        Reverse the chaotic permutation.
        
        Args:
            data: Permuted data
            seed: Same seed used for permutation
            
        Returns:
            Original data
        """
        if len(data) == 0:
            return data
        
        n = len(data)
        
        # Generate same chaotic indices
        chaos_floats = self.generate_float_sequence(seed, n)
        
        # Record the swaps
        swaps = []
        for i in range(n - 1, 0, -1):
            j = int(chaos_floats[i] * (i + 1))
            swaps.append((i, j))
        
        # Reverse the swaps
        data_list = list(data)
        for i, j in reversed(swaps):
            data_list[i], data_list[j] = data_list[j], data_list[i]
        
        return bytes(data_list)


# Convenience instance with default parameters
_default_chaos = ChaosCrypto()


def chaos_mix(data: bytes, seed: bytes) -> bytes:
    """Mix data with chaotic sequence."""
    return _default_chaos.xor_mix(data, seed)


def generate_chaotic_nonce(seed: bytes, length: int = 16) -> bytes:
    """Generate a chaotic nonce."""
    return _default_chaos.generate_nonce(seed, length)


def permute_with_chaos(data: bytes, seed: bytes) -> bytes:
    """Permute data using chaos."""
    return _default_chaos.permute_bytes(data, seed)
