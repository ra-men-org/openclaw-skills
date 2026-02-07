#!/usr/bin/env python3
"""
/recall command - LLM-facilitated context building.

Searches across memories and institutional knowledge, then uses LLM to 
synthesize findings into coherent discussion context.
"""
import argparse
import subprocess
import sys
import json
import os
from pathlib import Path

def search_memories(query: str, k: int = 5):
    """Search personal memories using memory CLI."""
    cmd = ['memory', 'search', query, '--k', str(k)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        return []
    
    memories = []
    lines = result.stdout.strip().split('\n')
    
    for line in lines:
        if line.strip().startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.')):
            content = line.split('.', 1)[1].strip() if '.' in line else line
            memories.append({'content': content, 'source': 'memory'})
    
    return memories

def search_files_content(query: str, paths: list, k: int = 5):
    """Search file contents."""
    results = []
    query_lower = query.lower()
    
    for base_path in paths:
        if not os.path.exists(base_path):
            continue
            
        for root, dirs, files in os.walk(base_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in files:
                if not file.endswith('.md'):
                    continue
                    
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                    if query_lower in content.lower():
                        # Get more context for LLM synthesis
                        idx = content.lower().find(query_lower)
                        start = max(0, idx - 300)
                        end = min(len(content), idx + 500)
                        snippet = content[start:end].strip()
                        
                        results.append({
                            'source': filepath.replace(os.path.expanduser('~'), '~'),
                            'filename': file,
                            'content': snippet
                        })
                        
                        if len(results) >= k:
                            return results
                            
                except Exception:
                    continue
    
    return results

def search_institutional_knowledge(query: str, k: int = 5):
    """Search institutional knowledge."""
    search_paths = [
        os.path.expanduser('~/obsidian-notes'),
        os.path.expanduser('~/.openclaw/workspace/memory'),
        os.path.expanduser('~/.openclaw/workspace/mission-control'),
    ]
    
    return search_files_content(query, search_paths, k)

def synthesize_with_llm(query: str, memories: list, institutional: list):
    """Use LLM to synthesize context for discussion facilitation."""
    
    # Build context for LLM
    context_parts = []
    
    if memories:
        context_parts.append("## Personal Memories")
        for m in memories[:5]:
            content = m.get('content', '').strip()
            if content and not content.startswith('('):
                context_parts.append(f"- {content[:200]}")
    
    if institutional:
        context_parts.append("\n## Institutional Knowledge")
        for item in institutional[:5]:
            content = item.get('content', '').strip()
            source = item.get('filename', 'unknown')
            if content:
                context_parts.append(f"\nFrom {source}:")
                context_parts.append(f"{content[:400]}{'...' if len(content) > 400 else ''}")
    
    context_text = "\n".join(context_parts)
    
    if not context_text.strip():
        return None
    
    # Create synthesis prompt
    synthesis_prompt = f"""The user is asking about "{query}". I need to help them build context for a discussion.

Here is what I found in their knowledge base:

{context_text}

Please synthesize this into a coherent summary that:
1. Explains what "{query}" refers to based on the sources
2. Identifies key facts, goals, and current status
3. Highlights any decisions or preferences they've expressed
4. Notes any gaps or areas needing clarification
5. Is formatted for easy reading in Discord (use emojis, clear sections)

Keep it concise but comprehensive. The goal is to facilitate discussion, not overwhelm with details.
"""

    # Call LLM via openclaw agent
    try:
        result = subprocess.run(
            ['openclaw', 'agent', '--message', synthesis_prompt, '--local', '--json', '--timeout', '30'],
            capture_output=True,
            text=True,
            timeout=35
        )
        
        if result.returncode == 0:
            # Parse JSON output from openclaw agent --json
            try:
                response = json.loads(result.stdout)
                # Extract the agent's reply from the response
                if 'messages' in response and len(response['messages']) > 0:
                    return response['messages'][-1].get('content', result.stdout.strip())
                return result.stdout.strip()
            except json.JSONDecodeError:
                # Fallback to raw output if JSON parsing fails
                return result.stdout.strip()
    except Exception as e:
        # Debug: print error to stderr but don't fail
        print(f"[Debug: LLM synthesis failed: {e}]", file=sys.stderr)
        pass
    
    return None

def format_simple_output(query: str, memories: list, institutional: list):
    """Fallback: Format without LLM synthesis."""
    
    is_project = any(kw in query.lower() for kw in 
        ['project', 'system', 'platform', 'app', 'tool', 'service', 'autovid', 'manhwa'])
    
    print(f"🔍 Context Search: \"{query}\"\n")
    print("=" * 60)
    
    if is_project:
        print(f"\n📋 PROJECT OVERVIEW: {query.upper()}")
        print("-" * 40)
        
        project_files = [i for i in institutional if query.lower() in i.get('filename', '').lower()]
        
        if project_files:
            for item in project_files[:3]:
                snippet = item.get('content', '').strip()[:300]
                if snippet:
                    print(f"\n  {snippet}...")
                    print(f"  📄 {item.get('filename', 'unknown')}")
        
        related = [i for i in institutional if i not in project_files]
        if related:
            print(f"\n📚 RELATED")
            for item in related[:3]:
                snippet = item.get('content', '').strip()[:200]
                if snippet:
                    print(f"  • {snippet}...")
    else:
        if memories:
            print(f"\n💭 PERSONAL MEMORIES")
            for m in memories[:5]:
                content = m.get('content', '').strip()[:200]
                if content:
                    print(f"  • {content}")
        
        if institutional:
            print(f"\n📚 KNOWLEDGE BASE")
            for item in institutional[:5]:
                snippet = item.get('content', '').strip()[:200]
                if snippet:
                    print(f"  • {snippet}...")
    
    print(f"\n💡 Found {len(memories) + len(institutional)} sources")

def main():
    parser = argparse.ArgumentParser(
        description='LLM-facilitated context search'
    )
    parser.add_argument('query', help='Search query / topic')
    parser.add_argument('--k', type=int, default=5, help='Number of results per category')
    parser.add_argument('--no-synth', action='store_true', help='Skip LLM synthesis')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    
    args = parser.parse_args()
    
    try:
        # Search
        memories = search_memories(args.query, args.k)
        institutional = search_institutional_knowledge(args.query, args.k)
        
        if args.json:
            print(json.dumps({
                'query': args.query,
                'memories': memories,
                'institutional': institutional
            }, indent=2))
            return
        
        # Try LLM synthesis first
        if not args.no_synth and (memories or institutional):
            synthesis = synthesize_with_llm(args.query, memories, institutional)
            if synthesis:
                print(f"🔍 Context for \"{args.query}\":\n")
                print(synthesis)
                print(f"\n💡 Based on {len(memories)} memories + {len(institutional)} documents")
                return
        
        # Fallback to simple format
        format_simple_output(args.query, memories, institutional)
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
