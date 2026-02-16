# VORTEX Protocol 🌀

**V**ariable **O**bfuscation through **R**otation, **T**ransformation, and **EX**tension

A sophisticated multi-layer obfuscation encryption protocol that combines compression, chaos theory, DNA encoding, permutation, bitwise rotation, and multi-stage encoding for maximum obfuscation.

## What is VORTEX?

VORTEX is not traditional encryption—it's a multi-layer **obfuscation system** that makes data unrecognizable through multiple rounds of transformations. Each round applies 8 distinct transformation layers:

1. **Compression** - zlib compression
2. **Chaos XOR (Stream A)** - XOR with chaotic keystream
3. **Byte Permutation** - Chaos-driven random byte shuffling
4. **Bitwise Rotation** - Individual byte rotation with chaos-determined amounts
5. **DNA Encoding** - Binary-to-nucleotide transformation (A, C, G, T)
6. **Chaos XOR (Stream D)** - Second XOR layer with different chaos seed
7. **Base85 Encoding** - ASCII85 encoding layer
8. **Base64 Encoding** - Final Base64 encoding layer

## Key Features

- 🌀 **Multi-Round Transformation** - Apply 1-N rounds (recommended: 3)
- 🔬 **Chaos Theory** - Logistic map with deterministic but unpredictable sequences
- 🧬 **DNA Encoding** - Binary data represented as genetic nucleotides
- 🔀 **Dynamic Permutation** - Chaos-driven byte shuffling
- 🔄 **Bit Rotation** - Per-byte bitwise rotation
- 📦 **Compression** - Built-in zlib compression
- 🎯 **Deterministic** - Same input + parameters = same output
- ⚡ **Reversible** - Perfect decryption with correct parameters

## Quick Start

### Installation

No additional dependencies beyond Python standard library!

```bash
cd vortex
```

### Basic Usage

```python
from src.vortex_crypto import VortexCrypto

# Create VORTEX instance
vortex = VortexCrypto()

# Encrypt with 3 rounds
message = "Secret message"
ciphertext = vortex.encrypt(message, rounds=3)

# Decrypt
decrypted = vortex.decrypt(ciphertext, rounds=3)

print(decrypted)  # "Secret message"
```

### Command Line Interface

```bash
# Encrypt
python vortex_cli.py encrypt "Your message" --rounds 3

# Decrypt
python vortex_cli.py decrypt "ciphertext..." --rounds 3

# Custom parameters
python vortex_cli.py encrypt "Data" --rounds 5 --seed 0.42 --chaos-r 3.8
```

### Run Examples

```bash
python examples\basic_example.py
```

## How It Works

Each encryption round transforms data through 8 sequential layers:

```
┌──────────────────────────────────────────────────────────┐
│                     PLAINTEXT                             │
└─────────────────────┬────────────────────────────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   1. Compression (zlib)    │
        │   Reduces size + adds      │
        │   complexity               │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   2. Chaos XOR (Stream A)  │
        │   XOR with logistic map    │
        │   generated keystream      │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   3. Byte Permutation      │
        │   Chaos-driven shuffle of  │
        │   byte positions           │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   4. Bitwise Rotation      │
        │   Rotate each byte by      │
        │   chaos-determined amount  │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   5. DNA Encoding          │
        │   Binary → Nucleotides     │
        │   00→A, 01→C, 10→G, 11→T   │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   6. Chaos XOR (Stream D)  │
        │   Second XOR layer with    │
        │   different seed           │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   7. Base85 Encoding       │
        │   ASCII85 transformation   │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   8. Base64 Encoding       │
        │   Final encoding layer     │
        └─────────────┬──────────────┘
                      │
┌─────────────────────▼────────────────────────────────────┐
│                 CIPHERTEXT (Round 1)                      │
│     (This becomes input for Round 2, etc.)                │
└───────────────────────────────────────────────────────────┘
```

With **3 rounds**, data passes through **24 transformation layers** total!

## Transformation Details

### Chaos Theory (Logistic Map)

The logistic map equation: **x_{n+1} = r · x_n · (1 - x_n)**

- **r parameter**: 3.9 (default, adjustable)
- **Initial seed**: 0.1267 (default, adjustable)
- **Per-round seeds**: Base seed + (round_number × 1000) + offset
- **Deterministic**: Same seed always produces same sequence
- **Chaotic**: Highly sensitive to initial conditions

### DNA Encoding

Each byte (8 bits) → 4 nucleotides (2 bits each):

| Bits | Nucleotide |
|------|------------|
| 00   | A (Adenine) |
| 01   | C (Cytosine) |
| 10   | G (Guanine) |
| 11   | T (Thymine) |

Example: Byte `10110001` → `GCAT`

### Permutation

- Generates deterministic random permutation using chaos bytes
- Each index gets 64-bit random value from chaos stream
- Sorts by random values to create permutation
- Inverse permutation computed for decryption

### Rotation

- Each byte rotated left by chaos-determined amount (0-7 bits)
- Rotation amount unique per byte
- Decryption rotates right by same amounts

## Security Considerations

### ⚠️ Important Notes

1. **Not Cryptographically Secure** - VORTEX is designed for **obfuscation**, not cryptographic security
2. **No Key Management** - Uses deterministic parameters, not secret keys
3. **No Authentication** - No built-in message authentication
4. **Research/Educational** - Not recommended for protecting sensitive data

### What VORTEX Is Good For

- ✅ **Obfuscation** - Making data unreadable without proper parameters
- ✅ **Experimentation** - Learning multi-layer transformations
- ✅ **Non-Critical Data** - Casual protection scenarios
- ✅ **Steganography** - Additional layer before steganographic encoding
- ✅ **Puzzles/CTF** - Creating interesting decryption challenges

### What VORTEX Is NOT

- ❌ **Not AES/ChaCha20** - Not a cryptographic cipher
- ❌ **Not Password Protection** - No password-based key derivation
- ❌ **Not for Sensitive Data** - Use proper encryption for sensitive data
- ❌ **Not Quantum-Resistant** - Makes no quantum resistance claims

## Parameters

### Customizing VORTEX

```python
vortex = VortexCrypto(
    chaos_seed=0.5,    # Initial chaos seed (0-1)
    chaos_r=3.95       # Logistic map parameter (3.5-4.0)
)
```

**Different parameters = different ciphertexts!**

Must use same parameters for encryption and decryption.

### Round Count

- **1 round**: Minimal obfuscation, fastest
- **3 rounds** (recommended): Good balance of security and performance
- **5+ rounds**: Maximum obfuscation, slower

Ciphertext size grows significantly with more rounds due to encoding layers!

## Performance

### Encryption Speed

| Data Size | Rounds | Time (approx) | Output Size |
|-----------|--------|---------------|-------------|
| 100 bytes | 1      | <10ms         | ~500 chars  |
| 100 bytes | 3      | ~20ms         | ~13KB       |
| 1KB       | 3      | ~200ms        | ~130KB      |
| 10KB      | 3      | ~20s          | ~13MB       |

**Note**: Output size grows exponentially with rounds due to encoding layers!

## Examples

### Example 1: Simple Encryption

```python
from src.vortex_crypto import encrypt, decrypt

# Using convenience functions
cipher = encrypt("Hello, World!", rounds=3)
plain = decrypt(cipher, rounds=3)
```

### Example 2: Custom Parameters

```python
from src.vortex_crypto import VortexCrypto

# Custom chaos parameters
vortex = VortexCrypto(chaos_seed=0.777, chaos_r=3.87)

cipher = vortex.encrypt("Secret data", rounds=2)
plain = vortex.decrypt(cipher, rounds=2)
```

### Example 3: Different Round Counts

```python
vortex = VortexCrypto()

# Light obfuscation
cipher1 = vortex.encrypt("Data", rounds=1)

# Medium obfuscation
cipher2 = vortex.encrypt("Data", rounds=3)

# Heavy obfuscation
cipher5 = vortex.encrypt("Data", rounds=5)

# Each produces different ciphertexts with different sizes!
```

## Testing

Run the test suite:

```bash
python tests\test_vortex.py
```

Expected output:
```
Running VORTEX tests...
✓ Basic encryption/decryption
✓ Multiple rounds
✓ Empty string
✓ Long text
✓ Special characters
✓ DNA encoding
✓ Permutation
✓ Rotation
✓ Chaos determinism
✓ Different seeds

Results: 10 passed, 0 failed
```

## Project Structure

```
vortex/
├── src/
│   ├── __init__.py
│   └── vortex_crypto.py       # Main VORTEX implementation
│
├── examples/
│   └── basic_example.py       # Usage demo
│
├── tests/
│   └── test_vortex.py         # Test suite
│
├── vortex_cli.py              # Command-line interface
└── README.md                  # This file
```

## Comparison with Other Protocols

| Feature | VORTEX | HELIX | Traditional AES |
|---------|--------|-------|-----------------|
| **Type** | Obfuscation | Hybrid Encryption | Symmetric Cipher |
| **Layers** | 8 per round | 3 (DNA+Chaos+ChaCha20) | 1 (AES) |
| **Chaos Theory** | ✅ Core component | ✅ Part of hybrid | ❌ No |
| **DNA Encoding** | ✅ Per round | ✅ Always applied | ❌ No |
| **Compression** | ✅ Built-in | ❌ No | ❌ No |
| **Key Management** | Parameters only | ECDH + sessions | Secret keys |
| **Use Case** | Obfuscation | Secure encryption | Secure encryption |

## Frequently Asked Questions

**Q: Is VORTEX secure for sensitive data?**  
A: No, VORTEX is designed for obfuscation, not cryptographic security. Use proven encryption like AES or ChaCha20 for sensitive data.

**Q: Why does the ciphertext get so large?**  
A: Each round applies Base85 and Base64 encoding, which expand data size. The expansion is: ~1.75x per round, so 3 rounds ≈ 5.3x expansion (before compression benefits).

**Q: Can I use VORTEX with a password?**  
A: Currently, VORTEX uses chaos parameters (seed, r) not passwords. You could hash a password to generate seed/r values, but proper key derivation isn't built-in.

**Q: What if I forget the round count?**  
A: Decryption will fail. The round count must match exactly between encryption and decryption.

**Q: Is it quantum-resistant?**  
A: VORTEX makes no quantum resistance claims. It's an obfuscation system, not a quantum-safe cipher.

**Q: Can I add more rounds arbitrarily?**  
A: Technically yes, but output size grows exponentially and performance degrades. 1-5 rounds recommended.

## License

MIT License - See parent CipherLand project for details

## Part of CipherLand

VOR TEX is one encryption protocol within the **CipherLand** project. See the parent directory for other protocols like HELIX (hybrid encryption with DNA, Chaos, and ChaCha20-Poly1305).

---

**VORTEX** - Transform data through chaos! 🌀🧬📦
