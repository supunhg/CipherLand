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
└── README.md              # This file
```

---

## Quick Start (HELIX)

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

While CipherLand protocols use proven cryptographic primitives (ECDH, ChaCha20-Poly1305, HKDF, etc.), the overall protocol designs are experimental and should be thoroughly reviewed before production use.

**For production systems:**
- Conduct security audits
- Perform penetration testing
- Review protocol implementations
- Use established cryptographic libraries

---

## License

MIT License - See individual protocol directories for details

---

## Explore HELIX

Ready to dive in? Check out the **[HELIX Protocol](helix/)** for a complete encryption solution with DNA cryptography and chaos theory.

```python
from src.client import CipherLandClient

# It's this simple
client = CipherLandClient()
client.connect(password="secure_password")
result = client.encrypt_text("Top secret!")
decrypted = client.decrypt_text(result['ciphertext'], result['nonce'], result['aad'])
client.close()
```

**[→ Get Started with HELIX](helix/README.md)**
