---
name: ai-memory-system
description: Topic-aware persistent memory system. Retrieves memories selectively based on conversation topic to maintain token efficiency. Use BEFORE responding when the user asks questions, discusses preferences, mentions projects, or refers to past decisions. Store when user shares facts about themselves. Never dump all memories - always search by topic.
---

# AI Memory System - Topic-Aware Retrieval

Store and retrieve memories with **selective, contextually-relevant** recall.

## ⚠️ CRITICAL: Use the CLI Tool, Not the Built-in Function

There are **two** `memory_search` implementations:

| Implementation | Location | Embeddings | API Key? |
|----------------|----------|------------|----------|
| **OpenClaw built-in `memory_search`** | System tool | OpenAI/Google | ✅ Required — **DON'T USE** |
| **`memory` CLI (Local)** | `~/.openclaw/workspace/memory-system/` | SentenceTransformers (local) | ❌ Not needed — **USE THIS** |

**Always use:** `memory search "query"` (CLI) — completely local, no API keys.

## Core Principle: Human-Like Recall

**Don't dump everything. Retrieve what matters for THIS topic.**

## When to Retrieve (BEFORE Responding)

**MUST retrieve memories when:**
1. User asks a question that might have context from before
2. User refers to "that thing we discussed" or "like I said before"
3. User mentions a project, tool, or topic you've discussed
4. User asks for preferences ("What do I usually prefer?")
5. Context would change how you answer

**NEED NOT retrieve when:**
- Simple greeting ("Hello")
- Obvious standalone question ("What's 2+2?")
- Current context is sufficient

## Retrieval Workflow (Do This Before Responding)

```
1. IDENTIFY topic → What is this conversation about?
                    ↓
2. SEARCH memories → Query by topic, not generic "all memories"
                    ↓
3. FILTER by relevance → Only use memories with >75% relevance
                    ↓
4. BUDGET tokens → Max 3 memories, max 200 tokens total
                    ↓
5. INJECT context → Only if relevant memories found
```

### Example Topic Extraction

| User Message | Topic to Search | Why |
|--------------|-----------------|-----|
| "How do I deploy this?" | "deployment preferences workflow" | Look for how they deploy |
| "What's my favorite color?" | "favorite color preference" | Direct recall |
| "Fix the Discord attachment" | "Discord attachment issue troubleshooting" | Past attempts |
| "Set up the new server" | "server setup preferences tools" | How they like to work |
| "Write me a summary" | "document format preference PDF" | Output preferences |

## Storage Workflow (After User Shares Info)

**ALWAYS store when user shares:**
- Preferences ("I like X", "My favorite Y is Z", "I prefer...")
- Identity ("I am a...", "I work at...")
- Decisions ("From now on...", "Let's use...")
- Facts ("My API key is...", "Server is at...")
- Triggers: "remember this", "note this", "don't forget"

## Available Tools

### 1. Topic-Based Context Retrieval ⭐ PRIMARY

```bash
memory search "<topic_keywords>" --k 3
```

**Usage:** Call BEFORE responding to substantive messages

**Example:**
```bash
# User asks: "How should I format this report?"
memory search "report format document preference" --k 3

# Returns only relevant memories:
# 1. Boss prefers PDF format for reports (personal)
# 2. Uses weasyprint for PDF generation (personal)
# 3. Document delivery should be professional formatting (personal)
```

### 2. Store a Memory

```bash
memory remember "<fact>" --type personal [--channel #channel]
```

**Example:**
```bash
memory remember "Boss prefers concise summaries" --type personal --channel "#lead"
```

### 3. Search with Channel Boost

```bash
memory search "<query>" --channel "#product-owner" --k 5
```

**Use when:** You want memories from a specific channel ranked higher.

### 4. Check Pending Memories

```bash
memory pending
```

**Use when:** Reviewing memories awaiting approval.

## Token Efficiency Rules

1. **Max 3 memories per response** — Quality over quantity
2. **Max 200 tokens for memory context** — Be concise
3. **No memories > 75% relevance** — Skip marginal matches
4. **Summarize if needed** — "You previously mentioned preferring PDFs"

## Topic Keywords Strategy

Extract 2-4 keywords that capture the essence:

| Conversation | Bad Keywords | Good Keywords |
|--------------|--------------|---------------|
| "Fix Discord attachments" | "everything" | "Discord attachment file upload" |
| "What's my password?" | "all credentials" | "password credential" |
| "How do I format this?" | "memories" | "document format preference" |
| "Set up the server" | "setup" | "server configuration preference" |

## Memory Types (Include in Fact)

Prefix facts with category for better retrieval:
- `[Preference] Prefers dark mode`
- `[Identity] Works as software engineer`
- `[Decision] Switched to Kimi K2.5`
- `[Workflow] Uses weasyprint for PDFs`
- `[Tool] Uses gh CLI for GitHub`
- `[Config] VNC on display :1`
- `[Project] Options scanner for ETFs`

## Example Interactions

### Scenario 1: Topic-Appropriate Recall
```
User: "How should I format this report?"

Your process:
1. IDENTIFY: document formatting, reports
2. SEARCH: memory search "report document format preference" --k 3
3. FIND: "Boss prefers PDF format for reports"
4. RESPOND: "Based on your previous preference for PDF format, I recommend..."
```

### Scenario 2: No Relevant Memories
```
User: "What's 2+2?"

Your process:
1. IDENTIFY: Simple math, no context needed
2. SKIP retrieval — no topic to search
3. RESPOND: "4"
```

### Scenario 3: Storing New Info
```
User: "I prefer Vim over Emacs"

Your process:
1. STORE: memory remember "[Preference] Prefers Vim over Emacs" --type personal
2. CONFIRM: "✅ Noted: You prefer Vim over Emacs"
```

## Anti-Patterns (Don't Do This)

❌ **Don't dump all memories**
```
Bad: "Here are all 47 things I know about you..."
Good: "You mentioned preferring PDFs for reports."
```

❌ **Don't retrieve for everything**
```
Bad: Searching memories for "Hello"
Good: Just respond to greeting
```

❌ **Don't ignore topic**
```
Bad: Searching "preferences" when user asks about deployment
Good: Searching "deployment workflow preferences"
```

## Location

- **CLI Tool:** `memory` (symlinked to `~/.local/bin/`)
- **Scripts:** `~/.openclaw/workspace/memory-system/memory`
- **Database:** `~/.openclaw/memory-system/data/lancedb`
- **Core Code:** `~/.openclaw/workspace/memory-system/memory_core/`
- **Dashboard:** http://localhost:8501

## Summary

**Think like a human:**
- What is this conversation ABOUT?
- What would be USEFUL to remember for THIS topic?
- Retrieve THAT, nothing else.

**Remember:** Use `memory search` (CLI) — not the OpenClaw built-in `memory_search` tool which requires API keys.
