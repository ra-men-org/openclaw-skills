---
name: memory-commands
description: Memory management commands for Discord. Use when user types "/remember" to extract and store facts from recent conversation, or "/recall" to search and synthesize context from memories and institutional knowledge. Trigger phrases include "/remember", "/recall"
---

# Memory Commands

Discord slash commands for LLM-facilitated context building across your knowledge ecosystem.

## Philosophy

**Context, not just search.**

The `/recall` command doesn't dump raw results — it uses an LLM to:
1. **Synthesize** scattered information into coherent understanding
2. **Identify** key facts, goals, and current status  
3. **Surface** decisions and preferences you've expressed
4. **Format** for easy discussion facilitation

---

## Commands

### /remember
Extract facts from recent conversation and store them to memory.

**Usage:** Type `/remember` in Discord

**What it does:**
1. Fetches last ~10 messages from the channel
2. Analyzes for extractable facts (preferences, decisions, identity, workflow)
3. Auto-stores high-confidence facts (≥80%)
4. Queues low-confidence facts for approval

---

### /recall
**LLM-facilitated context synthesis** across your entire knowledge base.

**Usage:** `/recall <query>`

**Example:** `/recall autovid`

**What it does:**

```
1. SEARCH PHASE
   ├── Personal memories (facts, preferences, decisions)
   ├── Institutional knowledge (GTD, projects, docs)
   └── Active context (WORKING.md, activities)

2. SYNTHESIS PHASE (LLM-powered)
   ├── Explains what the query refers to
   ├── Identifies key facts, goals, status
   ├── Highlights your decisions/preferences
   └── Notes gaps needing clarification

3. OUTPUT PHASE
   └── Formatted for Discord discussion
```

**Example output for `/recall autovid`:**

```
🔍 Context for "autovid":

📋 WHAT IT IS
AutoVid is your AI-powered video generation platform that automates 
faceless YouTube content creation. It's a TypeScript/Node.js monorepo 
running on duckperf.

🎯 GOALS
• Automate full video pipeline: research → script → render → upload
• Test profitable niches at scale
• Target: $3K-25K/mo at scale with $2-8 RPM

📊 CURRENT STATUS
• 11 of 36 epics completed (PRD 1-10 + Epics 14, 19)
• Active development on duckperf
• Tech stack: Remotion, Claude SDK, Next.js, Azure TTS

💭 YOUR PREFERENCES
• You want autovid in its own Discord channel (separate from manhwa)
• Project category to include both roblox game and autovid channels

❓ GAPS
• Niche selection strategy not fully documented
• Monetization timeline unclear

💡 Based on 3 memories + 4 documents
```

---

## Data Sources

| Source | Content | Used For |
|--------|---------|----------|
| Memory system | Personal facts, preferences | Your decisions, identity |
| `~/obsidian-notes` | GTD, projects, research | Institutional knowledge |
| `~/.openclaw/workspace` | WORKING.md, activities | Active context |

---

## Implementation

**Scripts:**
- `scripts/remember.py` — Fact extraction and storage
- `scripts/recall.py` — Search + LLM synthesis

**No API keys needed** — uses local SentenceTransformers for embeddings.
