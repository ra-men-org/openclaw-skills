#!/usr/bin/env python3
"""Store a memory fact to the AI Memory System."""

import sys
import argparse

# Add memory system to path
sys.path.insert(0, '/home/ubuntu/.openclaw/workspace/memory-system')

from memory_core.tools import MemoryTools

def main():
    parser = argparse.ArgumentParser(description='Store a memory fact')
    parser.add_argument('fact', help='The fact to remember')
    parser.add_argument('--type', '-t', default='personal',
                       help="Memory type: 'personal' or 'document' (default: personal)")
    parser.add_argument('--confidence', '-c', type=float, default=0.9,
                       help='Confidence score 0-1 (default: 0.9)')
    
    args = parser.parse_args()
    
    try:
        tools = MemoryTools()
        result = tools.remember(
            content=args.fact,
            memory_type=args.type,
            confidence=args.confidence
        )
        
        print(f"✅ Stored: {args.fact}")
        print(f"   Type: {args.type}")
        print(f"   Confidence: {args.confidence:.0%}")
        print(f"   ID: {result}")
            
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
