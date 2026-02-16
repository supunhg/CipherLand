"""
Server startup script for easy launching.
"""

import os
import sys

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.api import run_server
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == '__main__':
    host = os.getenv('API_HOST', '127.0.0.1')
    port = int(os.getenv('API_PORT', 5000))
    cert_path = os.getenv('DNA_CERTIFICATE_PATH', 'certificates/server_dna.dat')
    
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║   🧬  CipherLand - DNA-Chaos Encryption Server  🌀   ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    print(f"    Host: {host}")
    print(f"    Port: {port}")
    print(f"    Certificate: {cert_path}")
    print()
    print("    Press Ctrl+C to stop the server")
    print()
    print("=" * 60)
    print()
    
    try:
        run_server(host, port, cert_path, debug=True)
    except KeyboardInterrupt:
        print("\n\n[*] Server stopped by user")
    except Exception as e:
        print(f"\n\n[!] Server error: {e}")
        sys.exit(1)
