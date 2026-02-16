# HELIX User Guide

Complete guide to using the HELIX encryption protocol.

## Table of Contents

1. [Installation](#installation)
2. [Starting the Server](#starting-the-server)
3. [Client Usage](#client-usage)
4. [API Reference](#api-reference)
5. [Examples](#examples)
6. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Virtual environment (recommended)

### Setup Steps

```bash
# Navigate to HELIX directory
cd helix

# Create virtual environment (optional but recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Starting the Server

### Option 1: Using run_server.py

```bash
python run_server.py
```

### Option 2: Custom Configuration

```python
from src.api import run_server

run_server(
    host='0.0.0.0',  # Listen on all interfaces
    port=5000,
    debug=False
)
```

### Environment Variables

Create a `.env` file:

```env
FLASK_ENV=production
HELIX_SESSION_TIMEOUT=3600
HELIX_MAX_SESSIONS=100
```

---

## Client Usage

### Basic Example

```python
from src.client import CipherLandClient

# Create client
client = CipherLandClient(
    server_url="http://127.0.0.1:5000"
)

# Connect and establish secure session
client.connect(password="your_password_here")

# Encrypt text
result = client.encrypt_text("Hello, HELIX!")

# Decrypt text
decrypted = client.decrypt_text(
    result['ciphertext'],
    result['nonce'],
    result['aad']
)

print(decrypted)  # "Hello, HELIX!"

# Close session
client.close()
```

### Context Manager Usage

```python
with CipherLandClient() as client:
    client.connect(password="my_password")
    
    result = client.encrypt_text("Secret data")
    decrypted = client.decrypt_text(
        result['ciphertext'],
        result['nonce'],
        result['aad']
    )
    
    # Session automatically closed on exit
```

### Binary Data Encryption

```python
# Read binary file
with open('document.pdf', 'rb') as f:
    data = f.read()

# Encrypt
result = client.encrypt(data)

# Decrypt
decrypted = client.decrypt(
    result['ciphertext'],
    result['nonce'],
    result['aad']
)

# Save decrypted file
with open('document_decrypted.pdf', 'wb') as f:
    f.write(decrypted)
```

### Multiple Messages in One Session

```python
client = CipherLandClient()
client.connect(password="session_password")

messages = ["First", "Second", "Third"]
encrypted_messages = []

# Encrypt multiple messages
for msg in messages:
    result = client.encrypt_text(msg)
    encrypted_messages.append(result)
    print(f"Counter: {result['counter']}")

# Decrypt all messages
for i, enc in enumerate(encrypted_messages):
    decrypted = client.decrypt_text(
        enc['ciphertext'],
        enc['nonce'],
        enc['aad']
    )
    print(f"{i+1}: {decrypted}")

client.close()
```

---

## API Reference

### Client Methods

#### `__init__(server_url="http://127.0.0.1:5000")`

Create a new client instance.

**Parameters:**
- `server_url` (str): HELIX server URL

#### `connect(password="", server_url=None)`

Establish secure session with server.

**Parameters:**
- `password` (str): Authentication password
- `server_url` (str, optional): Override default server URL

**Returns:** `bool` - True if successful

**Raises:** `Exception` if handshake fails

#### `encrypt(plaintext: bytes) -> dict`

Encrypt binary data with 3-layer protection.

**Parameters:**
- `plaintext` (bytes): Data to encrypt

**Returns:** dict with keys:
- `ciphertext` (str): Base64-encoded ciphertext
- `nonce` (str): Base64-encoded nonce
- `aad` (str): Base64-encoded additional data
- `counter` (int): Message counter

#### `decrypt(ciphertext: str, nonce: str, aad: str) -> bytes`

Decrypt binary data.

**Parameters:**
- `ciphertext` (str): Base64-encoded ciphertext
- `nonce` (str): Base64-encoded nonce
- `aad` (str): Base64-encoded additional data

**Returns:** `bytes` - Decrypted plaintext

#### `encrypt_text(text: str) -> dict`

Encrypt text string. Same return format as `encrypt()`.

#### `decrypt_text(ciphertext: str, nonce: str, aad: str) -> str`

Decrypt to text string.

#### `close() -> bool`

Close the session.

**Returns:** `bool` - True if successful

---

## Examples

### Example 1: Simple Text Encryption

```python
from src.client import CipherLandClient

client = CipherLandClient()
client.connect(password="demo123")

# Encrypt
result = client.encrypt_text("Top secret message!")

# Print encrypted data
print(f"Ciphertext: {result['ciphertext'][:50]}...")
print(f"Counter: {result['counter']}")

# Decrypt
decrypted = client.decrypt_text(
    result['ciphertext'],
    result['nonce'],
    result['aad']
)

print(f"Decrypted: {decrypted}")

client.close()
```

### Example 2: File Encryption

```python
import base64
from src.client import CipherLandClient

def encrypt_file(input_path, output_path, password):
    client = CipherLandClient()
    client.connect(password=password)
    
    # Read file
    with open(input_path, 'rb') as f:
        data = f.read()
    
    # Encrypt
    result = client.encrypt(data)
    
    # Save encrypted data
    encrypted_data = {
        'ciphertext': result['ciphertext'],
        'nonce': result['nonce'],
        'aad': result['aad'],
        'counter': result['counter']
    }
    
    import json
    with open(output_path, 'w') as f:
        json.dump(encrypted_data, f)
    
    client.close()
    print(f"✓ File encrypted: {output_path}")

def decrypt_file(input_path, output_path, password):
    client = CipherLandClient()
    client.connect(password=password)
    
    # Read encrypted data
    import json
    with open(input_path, 'r') as f:
        encrypted_data = json.load(f)
    
    # Decrypt
    decrypted = client.decrypt(
        encrypted_data['ciphertext'],
        encrypted_data['nonce'],
        encrypted_data['aad']
    )
    
    # Save decrypted file
    with open(output_path, 'wb') as f:
        f.write(decrypted)
    
    client.close()
    print(f"✓ File decrypted: {output_path}")

# Usage
encrypt_file('document.txt', 'document.enc', 'my_password')
decrypt_file('document.enc', 'document_decrypted.txt', 'my_password')
```

### Example 3: Error Handling

```python
from src.client import CipherLandClient

client = CipherLandClient()

try:
    # Connect
    client.connect(password="test123")
    
    # Encrypt
    result = client.encrypt_text("Test message")
    
    # Decrypt
    decrypted = client.decrypt_text(
        result['ciphertext'],
        result['nonce'],
        result['aad']
    )
    
    print(f"Success: {decrypted}")
    
except Exception as e:
    print(f"Error: {e}")
    
finally:
    # Always close session
    client.close()
```

---

## Troubleshooting

### Server Connection Issues

**Problem:** `Connection refused` error

**Solution:**
- Ensure server is running: `python run_server.py`
- Check server URL matches client configuration
- Verify firewall settings

### Import Errors

**Problem:** `ModuleNotFoundError: No module named 'src'`

**Solution:**
- Ensure you're in the correct directory
- Check that `src/` folder exists
- Install dependencies: `pip install -r requirements.txt`

### Decryption Failures

**Problem:** Decryption returns wrong data or fails

**Solution:**
- Verify you're using the correct nonce and AAD from encryption
- Ensure session hasn't expired (default: 1 hour)
- Check that encryption and decryption use the same session
- Don't modify ciphertext, nonce, or AAD between encrypt/decrypt

### Session Expired

**Problem:** `Session not found or expired` error

**Solution:**
- Sessions expire after inactivity (default: 3600 seconds)
- Reconnect with `client.connect()`
- Increase timeout in server configuration

### Performance Issues

**Problem:** Slow encryption/decryption

**Causes:**
- Large data (DNA/Chaos layers add overhead)
- Network latency (use local server for testing)
- Debug mode enabled on server

**Solutions:**
- Process data in chunks for large files
- Use production mode for server
- Consider batch operations

---

## Advanced Usage

### Custom Server Configuration

```python
# server.py
from src.api import app, run_server

# Custom middleware
@app.before_request
def log_request():
    print(f"Request: {request.method} {request.path}")

# Run with custom settings
run_server(
    host='0.0.0.0',
    port=8080,
    debug=False
)
```

### Session Management

```python
# Check active sessions (server-side)
from src.session_manager import get_session_manager

manager = get_session_manager()

# List all sessions
sessions = manager.list_sessions()
print(f"Active sessions: {len(sessions)}")

# Cleanup expired sessions
manager.cleanup_expired_sessions()
```

---

## Best Practices

1. **Always close sessions** - Use context managers or explicit `close()` calls
2. **Use strong passwords** - For handshake authentication
3. **Store encrypted data properly** - Save ciphertext, nonce, and AAD together
4. **Handle errors gracefully** - Wrap operations in try/except blocks
5. **Don't reuse nonces** - The protocol handles this automatically
6. **Run server in production mode** - Disable debug for production
7. **Use HTTPS in production** - Protect the API communication channel
8. **Monitor sessions** - Clean up expired sessions regularly

---

## Security Considerations

- HELIX provides 3-layer encryption, but the API communication should also be secured (use HTTPS)
- Passwords used in `connect()` are part of key derivation - use strong passwords
- Sessions have idle timeouts - this is a security feature
- Message counters prevent replay attacks - never reuse old encrypted messages
- The server should be run in a secure environment with proper access controls

---

## Getting Help

- Check the examples in `examples/` directory
- Review test cases in `tests/` for usage patterns
- See main README.md for protocol details
- Report issues to the CipherLand project

---

**HELIX Protocol** - Maximum security through triple-layer protection
