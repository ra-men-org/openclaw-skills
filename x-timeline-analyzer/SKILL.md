---
name: x-timeline-analyzer
description: Scan and analyze X/Twitter timeline for common themes, popular headlines, and sentiment. Use when user types "/scanx" or asks about their X timeline, wants to know what's trending in their feed, or requests analysis of current X content. Trigger phrases include "/scanx", "scan my x timeline", "what's trending on x", "analyze my twitter feed", "x timeline themes", "popular headlines on x"
---

# X Timeline Analyzer

Scan and analyze your X/Twitter timeline to extract themes, popular headlines, and overall sentiment.

## Usage

Type `/scanx` to scan your timeline, or run the scan script directly:

```bash
python3 ~/.openclaw/skills/x-timeline-analyzer/scripts/scan.py
```

## What It Analyzes

- **Themes**: Categorizes tweets by topic (OpenClaw, AI coding, Crypto, YouTube, Markets, Security, SaaS)
- **Sentiment**: Detects bullish/bearish/excited/concerned signals
- **Headlines**: Extracts notable tweets and quotes
- **Volume**: Shows which topics dominate your feed

## Output Format

```
📊 X TIMELINE ANALYSIS
============================================================
Generated: 2026-02-06 21:45 UTC
Tweets analyzed: 50

🎯 TOP THEMES
----------------------------------------
🔥 OpenClaw: 12 tweets
🔥 AI Coding: 8 tweets
• Crypto: 5 tweets

🎭 SENTIMENT
----------------------------------------
Dominant mood: Excited (15 signals)

📰 NOTABLE HEADLINES
----------------------------------------
• "Malware found in top downloaded skill on clawhub..."
• "Claude 4.5 can manage army of Codex agents..."

============================================================
```

## Requirements

- `bird` CLI must be installed and authenticated with X/Twitter
- Internet connection for fetching timeline
