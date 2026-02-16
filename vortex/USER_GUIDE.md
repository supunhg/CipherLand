# VORTEX User Guide

Complete guide to using the VORTEX multi-layer obfuscation protocol.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Python API](#python-api)
3. [Command-Line Interface](#command-line-interface)
4. [Advanced Usage](#advanced-usage)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)

---

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Standard library only (no external dependencies!)

### Verify Installation

```bash
cd vortex
python -c "from src.vortex_crypto import VortexCrypto; print('VORTEX ready!')"
```

## Python API

### Basic Encryption/Decryption

#### Using Convenience Functions

```python
from src.vortex_crypto import encrypt, decrypt

# Encrypt with default settings (3 rounds)
ciphertext = encrypt("My secret message")

# Decrypt
plaintext = decrypt(ciphertext)

print(plaintext)  # "My secret message"
```

#### Using VortexCrypto Class

```python
from src.vortex_crypto import VortexCrypto

# Create VORTEX instance
vortex = VortexCrypto()

# Encrypt with custom round count
ciphertext = vortex.encrypt("Data to protect", rounds=5)

# Decrypt (must use same round count!)
plaintext = vortex.decrypt(ciphertext, rounds=5)
```

### Custom Parameters

#### Changing Chaos Parameters

```python
from src.vortex_crypto import VortexCrypto

# Custom chaos seed and r parameter
vortex = VortexCrypto(
    chaos_seed=0.777,    # Initial seed (must be 0 < seed < 1)
    chaos_r=3.87         # Logistic map param (recommended: 3.5-4.0)
)

# Encrypt
cipher = vortex.encrypt("Sensitive data", rounds=3)

# IMPORTANT: Must use same parameters to decrypt!
vortex_decrypt = VortexCrypto(chaos_seed=0.777, chaos_r=3.87)
plain = vortex_decrypt.decrypt(cipher, rounds=3)
```

#### Different Round Counts

```python
vortex = VortexCrypto()

# 1 round - fast, minimal obfuscation
cipher1 = vortex.encrypt("Quick test", rounds=1)

# 3 rounds - recommended balance
cipher3 = vortex.encrypt("Standard protection", rounds=3)

# 5 rounds - maximum obfuscation
cipher5 = vortex.encrypt("Max security", rounds=5)

# Decrypt with matching rounds
plain1 = vortex.decrypt(cipher1, rounds=1)
plain3 = vortex.decrypt(cipher3, rounds=3)
plain5 = vortex.decrypt(cipher5, rounds=5)
```

### Working with Files

#### Encrypt File Contents

```python
from src.vortex_crypto import VortexCrypto

vortex = VortexCrypto()

# Read file
with open("document.txt", "r", encoding="utf-8") as f:
    content = f.read()

# Encrypt
ciphertext = vortex.encrypt(content, rounds=3)

# Save encrypted
with open("document.vortex", "w", encoding="utf-8") as f:
    f.write(ciphertext)

print("File encrypted successfully!")
```

#### Decrypt File Contents

```python
from src.vortex_crypto import VortexCrypto

vortex = VortexCrypto()

# Read encrypted file
with open("document.vortex", "r", encoding="utf-8") as f:
    ciphertext = f.read()

# Decrypt
plaintext = vortex.decrypt(ciphertext, rounds=3)

# Save decrypted
with open("document_decrypted.txt", "w", encoding="utf-8") as f:
    f.write(plaintext)

print("File decrypted successfully!")
```

### Binary Data

```python
from src.vortex_crypto import VortexCrypto

vortex = VortexCrypto()

# Read binary file
with open("image.png", "rb") as f:
    binary_data = f.read()

# VORTEX expects strings, so encode to base64 first
import base64
b64_data = base64.b64encode(binary_data).decode('utf-8')

# Encrypt the base64 string
ciphertext = vortex.encrypt(b64_data, rounds=3)

# Save
with open("image.vortex", "w", encoding="utf-8") as f:
    f.write(ciphertext)

# --- DECRYPTION ---

# Read encrypted
with open("image.vortex", "r", encoding="utf-8") as f:
    ciphertext = f.read()

# Decrypt
b64_data = vortex.decrypt(ciphertext, rounds=3)

# Decode from base64
binary_data = base64.b64decode(b64_data)

# Save binary file
with open("image_decrypted.png", "wb") as f:
    f.write(binary_data)
```

## Command-Line Interface

### Basic Commands

#### Encrypt Text

```bash
python vortex_cli.py encrypt "Your message here"
```

Output:
```
Encrypted (3 rounds): GXTsxnv...
```

#### Decrypt Text

```bash
python vortex_cli.py decrypt "GXTsxnv..."
```

Output:
```
Decrypted (3 rounds): Your message here
```

### Custom Parameters

#### Custom Round Count

```bash
python vortex_cli.py encrypt "Data" --rounds 5
python vortex_cli.py decrypt "cipher..." --rounds 5
```

#### Custom Chaos Parameters

```bash
python vortex_cli.py encrypt "Secret" --seed 0.42 --chaos-r 3.88 --rounds 3
python vortex_cli.py decrypt "cipher..." --seed 0.42 --chaos-r 3.88 --rounds 3
```

**Important**: Decryption must use exact same parameters!

### File Operations

#### Encrypt from File

```bash
# Read from file, write to file
python vortex_cli.py encrypt "$(Get-Content input.txt -Raw)" > output.vortex
```

#### Decrypt to File

```bash
# Read encrypted file, decrypt, save
python vortex_cli.py decrypt "$(Get-Content output.vortex -Raw)" > decrypted.txt
```

### CLI Options Reference

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--rounds` | `-r` | Number of encryption rounds | 3 |
| `--seed` | `-s` | Chaos initial seed (0-1) | 0.1267 |
| `--chaos-r` | `-c` | Logistic map parameter (3.5-4) | 3.9 |

### Help

```bash
python vortex_cli.py --help
python vortex_cli.py encrypt --help
python vortex_cli.py decrypt --help
```

## Advanced Usage

### Streaming Large Data

For very large data, process in chunks:

```python
from src.vortex_crypto import VortexCrypto

vortex = VortexCrypto()

# Split data into chunks
chunk_size = 10000  # 10KB chunks
data = "Very long data..." * 10000

chunks = [data[i:i+chunk_size] for i in range(0, len(data), chunk_size)]

# Encrypt each chunk
encrypted_chunks = []
for i, chunk in enumerate(chunks):
    cipher = vortex.encrypt(chunk, rounds=2)  # Fewer rounds for speed
    encrypted_chunks.append(cipher)
    print(f"Chunk {i+1}/{len(chunks)} encrypted")

# Decrypt chunks
decrypted_chunks = []
for i, cipher in enumerate(encrypted_chunks):
    plain = vortex.decrypt(cipher, rounds=2)
    decrypted_chunks.append(plain)
    print(f"Chunk {i+1}/{len(chunks)} decrypted")

# Reassemble
reconstructed = ''.join(decrypted_chunks)
assert reconstructed == data
```

### Parameter Storage

Store encryption parameters for later:

```python
from src.vortex_crypto import VortexCrypto
import json

# Encrypt with custom params
vortex = VortexCrypto(chaos_seed=0.555, chaos_r=3.92)
cipher = vortex.encrypt("Secret", rounds=4)

# Save parameters
params = {
    "chaos_seed": 0.555,
    "chaos_r": 3.92,
    "rounds": 4,
    "ciphertext": cipher
}

with open("encrypted.json", "w") as f:
    json.dump(params, f)

# --- LATER ---

# Load parameters
with open("encrypted.json", "r") as f:
    params = json.load(f)

# Decrypt using stored params
vortex = VortexCrypto(
    chaos_seed=params["chaos_seed"],
    chaos_r=params["chaos_r"]
)
plain = vortex.decrypt(params["ciphertext"], rounds=params["rounds"])
```

### Password-Based Parameters

Generate chaos parameters from password:

```python
from src.vortex_crypto import VortexCrypto
import hashlib

def password_to_params(password):
    """Convert password to chaos parameters"""
    # Hash password
    hash_bytes = hashlib.sha256(password.encode()).digest()
    
    # First 8 bytes -> seed (0-1)
    seed_int = int.from_bytes(hash_bytes[:8], 'big')
    seed = (seed_int % 1000000) / 1000000.0  # 0 to 1
    
    # Next 8 bytes -> r (3.5 to 4.0)
    r_int = int.from_bytes(hash_bytes[8:16], 'big')
    chaos_r = 3.5 + (r_int % 1000) / 2000.0  # 3.5 to 4.0
    
    return seed, chaos_r

# Usage
password = "MyStrongPassword123!"
seed, chaos_r = password_to_params(password)

vortex = VortexCrypto(chaos_seed=seed, chaos_r=chaos_r)
cipher = vortex.encrypt("Secret data", rounds=3)

# Decrypt with same password
seed, chaos_r = password_to_params(password)
vortex_decrypt = VortexCrypto(chaos_seed=seed, chaos_r=chaos_r)
plain = vortex_decrypt.decrypt(cipher, rounds=3)
```

### Integration with Other Tools

#### Using with HELIX

Combine VORTEX obfuscation with HELIX encryption:

```python
# First obfuscate with VORTEX
from vortex.src.vortex_crypto import VortexCrypto
vortex = VortexCrypto()
obfuscated = vortex.encrypt("Sensitive data", rounds=2)

# Then encrypt with HELIX
from helix.src.client import HELIXClient
helix = HELIXClient("http://localhost:5000")
session = helix.create_session()
encrypted = helix.encrypt_text(obfuscated)

# Double-layered protection!
```

## Best Practices

### ✅ DO

1. **Store parameters securely** - Without seed/r/rounds, decryption is impossible
2. **Use 3 rounds for balance** - Good obfuscation without excessive overhead
3. **Test decryption immediately** - Always verify encrypted data can be decrypted
4. **Document your parameters** - Keep track of chaos_seed, chaos_r, rounds used
5. **Handle errors gracefully** - VORTEX raises exceptions for invalid data

### ❌ DON'T

1. **Don't use for sensitive data** - VORTEX is obfuscation, not cryptographic security
2. **Don't lose parameters** - No parameters = no recovery
3. **Don't use excessive rounds** - 10+ rounds causes huge output sizes and slow processing
4. **Don't assume tamper-resistance** - No authentication, modified ciphertext may partially decrypt
5. **Don't rely on obscurity** - VORTEX algorithm is public, parameters are the only secret

### Parameter Guidelines

#### Chaos Seed

- **Range**: 0.0 to 1.0 (exclusive)
- **Good values**: 0.1 to 0.9
- **Avoid**: 0.0, 1.0, 0.5 (less chaotic)
- **Example**: 0.1267 (default), 0.777, 0.314159

#### Chaos R

- **Range**: 3.5 to 4.0
- **Chaotic zone**: 3.57 to 4.0
- **Recommended**: 3.8 to 3.99
- **Default**: 3.9 (highly chaotic)
- **Avoid**: Below 3.5 (not chaotic enough)

#### Rounds

- **Minimum**: 1 (basic obfuscation)
- **Recommended**: 3 (good balance)
- **Maximum practical**: 5-7 (performance degrades)
- **Avoid**: 10+ (exponential slowdown)

## Troubleshooting

### Problem: "Decryption failed" or garbage output

**Causes**:
- Wrong round count
- Wrong chaos parameters
- Corrupted ciphertext

**Solutions**:
```python
# Verify parameters match exactly
vortex_enc = VortexCrypto(chaos_seed=0.5, chaos_r=3.9)
cipher = vortex_enc.encrypt("Test", rounds=3)

vortex_dec = VortexCrypto(chaos_seed=0.5, chaos_r=3.9)  # SAME params
plain = vortex_dec.decrypt(cipher, rounds=3)  # SAME rounds
```

### Problem: "ValueError: Seed must be between 0 and 1"

**Cause**: Invalid chaos_seed parameter

**Solution**:
```python
# Bad
vortex = VortexCrypto(chaos_seed=1.5)  # ❌ Out of range

# Good
vortex = VortexCrypto(chaos_seed=0.5)  # ✅ Valid
```

### Problem: Very slow encryption/decryption

**Causes**:
- Too many rounds
- Large data size

**Solutions**:
```python
# Reduce rounds
cipher = vortex.encrypt(data, rounds=2)  # Instead of 5

# Or process in smaller chunks
chunk_size = 5000
chunks = [data[i:i+chunk_size] for i in range(0, len(data), chunk_size)]
```

### Problem: Huge ciphertext output

**Cause**: Encoding layers expand data exponentially per round

**Solution**:
- Use fewer rounds
- Compress before encryption (VORTEX already does zlib compression internally)
- Accept that multi-layer obfuscation increases size

**Size growth**:
- 1 round: ~5x original
- 2 rounds: ~25x original
- 3 rounds: ~125x original

### Problem: "UnicodeDecodeError" during decryption

**Causes**:
- Wrong parameters
- Corrupted ciphertext
- Not a VORTEX ciphertext

**Solution**:
```python
try:
    plain = vortex.decrypt(cipher, rounds=3)
except Exception as e:
    print(f"Decryption error: {e}")
    print("Check: parameters match, cipher not corrupted, correct rounds")
```

### Problem: Running from wrong directory

**Cause**: Python can't find `src.vortex_crypto`

**Solution**:
```bash
# Make sure you're in the vortex folder
cd d:\Dev_Projects\github\CipherLand\vortex

# Or use absolute imports
import sys
sys.path.append('d:/Dev_Projects/github/CipherLand/vortex')
from src.vortex_crypto import VortexCrypto
```

## Examples Index

See `examples/basic_example.py` for a complete working demo:

```bash
cd vortex
python examples\basic_example.py
```

This demonstrates:
- Basic encryption/decryption
- Multiple round counts (1, 2, 3, 5 rounds)
- Ciphertext size differences
- Successful decryption verification

## API Reference Quick Link

### VortexCrypto Class

```python
class VortexCrypto:
    def __init__(self, chaos_seed=0.1267, chaos_r=3.9):
        """Initialize VORTEX with chaos parameters"""
    
    def encrypt(self, plaintext: str, rounds: int = 3) -> str:
        """Encrypt plaintext with specified rounds"""
    
    def decrypt(self, ciphertext: str, rounds: int = 3) -> str:
        """Decrypt ciphertext with specified rounds"""
```

### Module-Level Functions

```python
def encrypt(plaintext: str, rounds: int = 3) -> str:
    """Convenience function with default parameters"""

def decrypt(ciphertext: str, rounds: int = 3) -> str:
    """Convenience function with default parameters"""
```

---

## Need More Help?

- Check `README.md` for protocol overview
- Run `python tests\test_vortex.py` to verify installation
- Review `src\vortex_crypto.py` source code for implementation details

**VORTEX** - Multi-layer obfuscation made easy! 🌀
