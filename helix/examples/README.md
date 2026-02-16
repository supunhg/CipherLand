# Running CipherLand Examples

## Quick Start

### Option 1: Direct Run (Recommended)

The examples are now configured to work directly:

```bash
# 1. Start the server in one terminal
python run_server.py

# 2. In another terminal, run examples
python examples\basic_example.py
python examples\multiple_messages.py
python examples\binary_encryption.py
```

### Option 2: Install Package (Alternative)

You can also install CipherLand as a package:

```bash
# Install in development mode
pip install -e .

# Now you can import from anywhere
python -c "from src.client import CipherLandClient; print('Success!')"

# Run examples
python examples\basic_example.py
```

## Prerequisites

Make sure the server is running before executing examples:

```bash
# Terminal 1: Start server
python run_server.py

# Terminal 2: Run examples
python examples\basic_example.py
```

## Troubleshooting

### "Connection refused" or "Connection error"

**Problem**: Examples can't connect to server

**Solution**: Make sure the server is running in another terminal:
```bash
python run_server.py
```

### "ModuleNotFoundError: No module named 'src'"

**Problem**: Python can't find the src module

**Solution**: The examples are now fixed! Just run them directly:
```bash
python examples\basic_example.py
```

Or install the package:
```bash
pip install -e .
```

### "Import error" for cryptography or flask

**Problem**: Missing dependencies

**Solution**: Install requirements:
```bash
pip install -r requirements.txt
```

## Example Descriptions

### basic_example.py
- Demonstrates simple connection and encryption
- Shows different encryption modes (DNA, Chaos, Standard)
- Perfect for getting started

### multiple_messages.py
- Shows how to encrypt multiple messages in one session
- Demonstrates message counters and session persistence
- Good for understanding session management

### binary_encryption.py
- Encrypts binary data (not just text)
- Shows hash verification
- Useful for file encryption applications

## Expected Output

### basic_example.py
```
============================================================
CipherLand - DNA-Chaos Hybrid Encryption Demo
============================================================

[1] Connecting to CipherLand server...
✓ Secure session established: abc123...
✓ Connected successfully!

[2] Encrypting message...
    Original: Hello, CipherLand! This is a top-secret message...
    Ciphertext (truncated): R0FBQUFBQm1Hd...
    Message counter: 1

[3] Decrypting message...
    Decrypted: Hello, CipherLand! This is a top-secret message...

✓ SUCCESS: Message decrypted correctly!
...
```

## Next Steps

After running the examples, try:

1. **Modify the examples** to encrypt your own data
2. **Build your own application** using the client library
3. **Explore the API** directly with curl or Postman
4. **Read the documentation** in USER_GUIDE.md

## Need Help?

- Check [USER_GUIDE.md](../USER_GUIDE.md) for detailed documentation
- Review [README.md](../README.md) for API reference
- Open an issue on GitHub for bugs
