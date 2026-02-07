#!/usr/bin/env python3
"""Search memories in the AI Memory System."""

import sys
import argparse
import json

# Add memory system to path
sys.path.insert(0, '/home/ubuntu/.openclaw/workspace/memory-system')

from memory_core.tools import MemoryTools

def main():
    parser = argparse.ArgumentParser(description='Search stored memories')
    parser.add_argument('query', help='Search query')
    parser.add_argument('--k', type=int, default=5,
                       help='Number of results (default: 5)')
    parser.add_argument('--json', '-j', action='store_true',
                       help='Output as JSON')
    parser.add_argument('--type', '-t', default='all',
                       help="Memory type filter: 'personal', 'document', or 'all' (default: all)")
    
    args = parser.parse_args()
    
    try:
        tools = MemoryTools()
        results = tools.search(args.query, k=args.k, memory_type=args.type)
        
        if args.json:
            print(json.dumps(results, indent=2, default=str))
        else:
            if not results:
                print("No memories found.")
                return
                
            print(f"Found {len(results)} memory(ies):\n")
            for i, r in enumerate(results, 1):
                print(f"{i}. {r['content']}")
                print(f"   Type: {r.get('type', 'unknown')}")
                print(f"   Confidence: {r.get('confidence', 0):.0%}")
                print()
                
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
