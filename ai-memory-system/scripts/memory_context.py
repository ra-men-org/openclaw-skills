#!/usr/bin/env python3
"""Get memory context for a user query (for agent use)."""

import sys
import argparse

# Add memory system to path
sys.path.insert(0, '/home/ubuntu/.openclaw/workspace/memory-system')

from memory_core.openclaw_integration import get_memory_context

def main():
    parser = argparse.ArgumentParser(
        description='Get relevant memory context for a user message'
    )
    parser.add_argument('message', help='The user message to get context for')
    
    args = parser.parse_args()
    
    try:
        context = get_memory_context(args.message)
        
        if context:
            print(context)
        else:
            print("No relevant memories found.")
                
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
