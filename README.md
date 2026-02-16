# CipherLand 🔐

**Advanced Encryption Protocol Suite**

CipherLand is a collection of cutting-edge encryption protocols and suites designed to provide maximum security through innovative cryptographic approaches.

---

## Encryption Protocols

### HELIX Protocol 🧬🌀

**H**ybrid **E**ncryption **L**ayer with **I**ntegrated **X**-chaos

A revolutionary 3-layer encryption protocol combining DNA cryptography, chaos theory, and ChaCha20-Poly1305 AEAD.

**Key Features:**
- 🧬 DNA nucleotide-based encoding (A, C, G, T)
- 🌀 Chaos theory keystream generation
- 🔐 ChaCha20-Poly1305 authenticated encryption
- 🤝 ECDH key exchange with DNA-MAC authentication
- 🛡️ Mandatory triple-layer protection
- 🌐 REST API with Python client library

**[Go to HELIX →](helix/)**

---

### VORTEX Protocol 🌀

**V**ariable **O**bfuscation through **R**otation, **T**ransformation, and **EX**tension

A sophisticated multi-layer obfuscation protocol using 8 transformation stages per round.

**Key Features:**
- 🌀 Multi-round transformation (1-N rounds)
- 🔬 Chaos theory with logistic maps
- 🧬 DNA encoding (binary → nucleotides)
- 🔀 Dynamic byte permutation
- 🔄 Bitwise rotation per byte
- 📦 Built-in compression (zlib)
- ⚡ Deterministic and reversible
- 🎯 No external dependencies

**[Go to VORTEX →](vortex/)**

---

## Project Structure

```
CipherLand/
├── helix/                  # HELIX protocol implementation
│   ├── src/               # Core protocol modules
│   ├── examples/          # Usage examples
│   ├── tests/             # Test suite
│   ├── README.md          # HELIX documentation
│   └── USER_GUIDE.md      # HELIX user guide
│
├── vortex/                 # VORTEX protocol implementation
│   ├── src/               # Core obfuscation engine
│   ├── examples/          # Usage examples
│   ├── tests/             # Test suite
│   ├── vortex_cli.py      # Command-line interface
│   ├── README.md          # VORTEX documentation
│   └── USER_GUIDE.md      # VORTEX user guide
│
└── README.md              # This file
```

---

## Quick Start

### HELIX (Hybrid Encryption)

```bash
# Navigate to HELIX directory
cd helix

# Install dependencies
pip install -r requirements.txt

# Start server
python run_server.py

# In another terminal, run examples
python examples\basic_example.py
```

### VORTEX (Multi-Layer Obfuscation)

```bash
# Navigate to VORTEX directory
cd vortex

# No dependencies to install! (stdlib only)

# Run examples
python examples\basic_example.py

# Or use CLI
python vortex_cli.py encrypt "Your message" --rounds 3
```

---

## About CipherLand

CipherLand is a research and development project exploring innovative approaches to encryption through the combination of:

- **Biological Abstractions** - DNA-based encoding
- **Mathematical Chaos** - Deterministic but unpredictable sequences
- **Proven Cryptography** - Industry-standard primitives
- **Novel Protocols** - Unique handshake and session management

Each protocol in CipherLand provides a different balance of security, performance, and innovation.

---

## Current Protocols

| Protocol | Status | Description |
|----------|--------|-------------|
| **HELIX** | ✅ Complete | DNA-Chaos-ChaCha20 hybrid with 3-layer protection |
| **VORTEX** | ✅ Complete | Multi-layer obfuscation with 8 transformation stages |
| *Future protocols coming soon* | | |

---

## Requirements

- Python 3.8+
- See individual protocol directories for specific dependencies

---

## Contributing

CipherLand is an experimental project. Feel free to explore, test, and provide feedback on the encryption protocols.

---

## Security Notice

**HELIX**: While HELIX uses proven cryptographic primitives (ECDH, ChaCha20-Poly1305, HKDF, etc.), the overall protocol design is experimental and should be thoroughly reviewed before production use.

**VORTEX**: VORTEX is designed for **obfuscation**, not cryptographic security. It does not provide cryptographic guarantees and should not be used for protecting sensitive data. Use proper encryption (like AES or HELIX) for sensitive information.

**For production systems:**
- Conduct security audits
- Perform penetration testing
- Review protocol implementations
- Use established cryptographic libraries

---

## License

MIT License - See individual protocol directories for details

---

## Explore the Protocols

### HELIX - Secure Encryption

Ready for production-grade hybrid encryption? Check out **[HELIX Protocol](helix/)**.

```python
from src.client import CipherLandClient

# Secure encryption with DNA + Chaos + ChaCha20
client = CipherLandClient()
client.connect(password="secure_password")
result = client.encrypt_text("Top secret!")
decrypted = client.decrypt_text(result['ciphertext'], result['nonce'], result['aad'])
client.close()
```

**[→ Get Started with HELIX](helix/README.md)**

### VORTEX - Multi-Layer Obfuscation

Want to obfuscate data through chaos? Try **[VORTEX Protocol](vortex/)**.

```python
from src.vortex_crypto import VortexCrypto

# 8-stage transformation per round
vortex = VortexCrypto()
ciphertext = vortex.encrypt("Secret message", rounds=3)
plaintext = vortex.decrypt(ciphertext, rounds=3)
```

**[→ Get Started with VORTEX](vortex/README.md)**
