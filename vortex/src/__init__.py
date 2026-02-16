"""
VORTEX - Variable Obfuscation through Rotation, Transformation, and EXtension
"""

from .vortex_crypto import VortexCrypto, encrypt, decrypt

__version__ = '1.0.0'
__all__ = ['VortexCrypto', 'encrypt', 'decrypt']
