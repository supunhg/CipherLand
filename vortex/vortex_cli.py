#!/usr/bin/env python3
"""
VORTEX Command Line Interface
Encrypt and decrypt messages using the VORTEX protocol.
"""

import sys
import os
import argparse

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vortex_crypto import VortexCrypto


def main():
    parser = argparse.ArgumentParser(
        description="VORTEX - Multi-layer obfuscation encryption",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s encrypt "Secret message" --rounds 3
  %(prog)s decrypt "ciphertext..." --rounds 3
  %(prog)s encrypt "Data" --rounds 5 --seed 0.42
        """
    )
    
    parser.add_argument(
        'mode',
        choices=['encrypt', 'decrypt'],
        help='Operation mode'
    )
    
    parser.add_argument(
        'text',
        help='Text to process'
    )
    
    parser.add_argument(
        '--rounds',
        type=int,
        default=3,
        help='Number of encryption rounds (default: 3)'
    )
    
    parser.add_argument(
        '--seed',
        type=float,
        default=0.1267,
        help='Chaos seed value 0-1 (default: 0.1267)'
    )
    
    parser.add_argument(
        '--chaos-r',
        type=float,
        default=3.9,
        help='Chaos R parameter (default: 3.9)'
    )
    
    args = parser.parse_args()
    
    # Create VORTEX instance with parameters
    vortex = VortexCrypto(chaos_seed=args.seed, chaos_r=args.chaos_r)
    
    try:
        if args.mode == 'encrypt':
            result = vortex.encrypt(args.text, args.rounds)
            print(result)
        else:
            result = vortex.decrypt(args.text, args.rounds)
            print(result)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
