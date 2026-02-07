#!/usr/bin/env python3
"""
/remember command - Extract facts from recent messages and store to memory.
"""
import argparse
import subprocess
import sys
import json
import os

# Add memory system to path
sys.path.insert(0, '/home/ubuntu/.openclaw/workspace/memory-system')

def fetch_recent_messages(channel_id: str, limit: int = 10):
    """Fetch recent messages from Discord channel."""
    # Use OpenClaw's message tool to read history
    # Since we can't directly call tools, we'll use the Discord API via environment
    # For now, this is a placeholder that will be called with the conversation context
    return []

def extract_facts_from_conversation(messages: list) -> list:
    """Extract facts from conversation messages."""
    # Combine messages into conversation text
    conversation = "\n".join([f"{m.get('author', 'User')}: {m.get('content', '')}" for m in messages])
    
    # Use the memory system's fact extraction
    from memory_core.fact_extraction import FactExtractor
    
    extractor = FactExtractor()
    facts = extractor.extract_facts(conversation)
    
    return facts

def store_facts(facts: list, channel: str = None):
    """Store extracted facts to memory."""
    auto_stored = []
    pending = []
    
    for fact in facts:
        if fact.confidence >= 0.8:
            # Auto-store high confidence facts
            cmd = ['memory', 'remember', fact.content]
            if channel:
                cmd.extend(['--channel', channel])
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                auto_stored.append(fact)
        else:
            pending.append(fact)
    
    return auto_stored, pending

def main():
    parser = argparse.ArgumentParser(description='Extract and store facts from conversation')
    parser.add_argument('--channel-id', required=True, help='Discord channel ID')
    parser.add_argument('--limit', type=int, default=10, help='Number of messages to analyze')
    parser.add_argument('--conversation', help='JSON array of messages (alternative to fetching)')
    
    args = parser.parse_args()
    
    try:
        # Parse conversation if provided
        if args.conversation:
            messages = json.loads(args.conversation)
        else:
            # Would need Discord API access to fetch messages
            print("Error: --conversation required (Discord message fetch not available)")
            sys.exit(1)
        
        if not messages:
            print("No messages to analyze")
            return
        
        # Extract facts
        facts = extract_facts_from_conversation(messages)
        
        if not facts:
            print("No facts detected in recent conversation")
            return
        
        # Store facts
        auto_stored, pending = store_facts(facts, args.channel_id)
        
        # Output results
        print(f"📊 Memory Analysis Results\n")
        print(f"Messages analyzed: {len(messages)}")
        print(f"Facts detected: {len(facts)}\n")
        
        if auto_stored:
            print(f"✅ Auto-stored ({len(auto_stored)} facts, confidence ≥80%):\n")
            for fact in auto_stored:
                print(f"  • {fact.content[:100]}{'...' if len(fact.content) > 100 else ''}")
            print()
        
        if pending:
            print(f"⏳ Pending approval ({len(pending)} facts, confidence <80%):\n")
            for fact in pending:
                print(f"  • [{fact.fact_type}] {fact.content[:80]}{'...' if len(fact.content) > 80 else ''} (confidence: {fact.confidence:.0%})")
            print(f"\nRun `memory pending` to review and approve")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
