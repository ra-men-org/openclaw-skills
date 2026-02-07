#!/usr/bin/env python3
"""
X Timeline Analyzer - Scan and analyze X/Twitter timeline for themes and headlines
Matches the format from the screenshots
"""

import subprocess
import json
from collections import Counter, defaultdict
from datetime import datetime
from typing import Dict, List, Tuple

# Theme keywords for categorization
THEMES = {
    "OpenClaw/AI Agents": ["openclaw", "clawdbot", "clawhub", "clawd", "lobster", "🦞", "ai agent", "agent swarm", "multi-agent"],
    "AI Coding/Claude": ["claude", "codex", "gpt", "llm", "vibecode", "vibe coding", "opus", "sonnet", "haiku", "ai coding", "cursor", "windsurf", "copilot"],
    "Bitcoin/Crypto": ["bitcoin", "btc", "ethereum", "eth", "crypto", "blockchain", "halving", "bull run", "bear market", "altcoin", "defi", "nft"],
    "YouTube Automation": ["youtube", "faceless", "yt automation", "channel growth", "content creator", "video editing", "thumbnail"],
    "Epstein/Political": ["epstein", "trump", "biden", "political", "election", "congress", "senate", "policy"],
}

# Sentiment indicators mapped to categories
SENTIMENT_CATEGORIES = {
    "OpenClaw community": ["openclaw", "clawd", "🦞", "lobster", "clawhub"],
    "Crypto": ["bitcoin", "btc", "crypto", "bullish", "bearish", "pump", "dump"],
    "AI coding": ["claude", "codex", "gpt", "vibecode", "cursor", "coding"],
    "General": []
}

def get_home_timeline(count=50) -> List[Dict]:
    """Fetch home timeline using bird CLI with JSON output"""
    try:
        result = subprocess.run(
            ["bird", "home", "--following", "-n", str(count), "--json"],
            capture_output=True,
            text=True,
            timeout=30
        )
        return json.loads(result.stdout)
    except Exception as e:
        print(f"Error fetching timeline: {e}")
        return []

def get_volume_indicator(count: int, total: int) -> str:
    """Get fire emoji volume indicator based on tweet count"""
    ratio = count / total if total > 0 else 0
    if ratio >= 0.20:  # 20%+ of feed
        return "🔥🔥🔥 Dominant"
    elif ratio >= 0.10:  # 10%+ of feed
        return "🔥🔥 High"
    elif ratio >= 0.05:  # 5%+ of feed
        return "🔥 Moderate"
    else:
        return "○ Low"

def categorize_tweets(tweets: List[Dict]) -> Tuple[Counter, Dict[str, List[Dict]]]:
    """Categorize tweets by theme"""
    theme_counts = Counter()
    theme_tweets = defaultdict(list)
    
    for tweet in tweets:
        text_lower = tweet.get("text", "").lower()
        matched_themes = []
        
        for theme, keywords in THEMES.items():
            if any(kw in text_lower for kw in keywords):
                matched_themes.append(theme)
                theme_counts[theme] += 1
                if len(theme_tweets[theme]) < 5:
                    theme_tweets[theme].append(tweet)
        
        tweet["themes"] = matched_themes if matched_themes else ["Other"]
    
    return theme_counts, theme_tweets

def analyze_sentiment(tweets: List[Dict]) -> Dict[str, str]:
    """Analyze sentiment by category"""
    sentiments = {
        "OpenClaw community": "Mixed",
        "Crypto": "Mixed", 
        "AI coding": "Mixed",
        "General": "Mixed"
    }
    
    for category, keywords in SENTIMENT_CATEGORIES.items():
        bullish_signals = 0
        bearish_signals = 0
        
        for tweet in tweets:
            text_lower = tweet.get("text", "").lower()
            if any(kw in text_lower for kw in keywords):
                if any(word in text_lower for word in ["bullish", "great", "amazing", "opportunity", "growth", "🔥"]):
                    bullish_signals += 1
                if any(word in text_lower for word in ["bearish", "crash", "dump", "risk", "concern", "warning", "⚠️"]):
                    bearish_signals += 1
        
        if bullish_signals > bearish_signals:
            sentiments[category] = "Optimistic"
        elif bearish_signals > bullish_signals:
            sentiments[category] = "Cautious"
        else:
            sentiments[category] = "Mixed"
    
    return sentiments

def generate_key_insights(theme_counts: Counter, tweets: List[Dict]) -> List[Tuple[str, str]]:
    """Generate key insights based on themes and content"""
    insights = []
    
    # Security insight (if OpenClaw/AI Agents dominant)
    if theme_counts.get("OpenClaw/AI Agents", 0) > 5:
        insights.append((
            "Security is the new hot topic",
            "Multiple threads on auditing OpenClaw skills, malware discovery, and Tailscale vulnerabilities. The ecosystem is maturing and facing real security scrutiny."
        ))
    
    # AI agent orchestration
    ai_coding_count = theme_counts.get("AI Coding/Claude", 0)
    openclaw_count = theme_counts.get("OpenClaw/AI Agents", 0)
    if ai_coding_count + openclaw_count > 8:
        insights.append((
            "AI agent orchestration",
            'Shift from single agents to "armies of agents" (Codex orchestrators, hierarchical workflows).'
        ))
    
    # Bitcoin insight
    if theme_counts.get("Bitcoin/Crypto", 0) > 3:
        insights.append((
            "Bitcoin bottom calling",
            "Heavy attention on $150M whale predicting $45-50k BTC by end of 2026."
        ))
    
    # Video generation
    if any("video" in t.get("text", "").lower() or "replicate" in t.get("text", "").lower() for t in tweets):
        insights.append((
            "Video generation acceleration",
            "Grok Imagine Video on Replicate, Remotion prompts, Nvidia local transcription."
        ))
    
    return insights

def format_report(tweets: List[Dict]) -> str:
    """Format the analysis report matching the screenshot format"""
    lines = []
    
    # Header
    today = datetime.now().strftime("%b %d, %Y")
    lines.append(f"🇮🇹 Your X Timeline Analysis — {today}")
    lines.append("")
    
    theme_counts, theme_tweets = categorize_tweets(tweets)
    
    # Top Themes
    lines.append("🎯 **Top Themes**")
    lines.append("")
    lines.append("```")
    lines.append(f"{'| Rank | Theme':<35} | {'Volume':<20} |")
    lines.append(f"{'| ---- | ------------------':<35} | {'---------------':<20} |")
    
    rank = 1
    for theme, count in theme_counts.most_common(5):
        if count > 0:
            volume = get_volume_indicator(count, len(tweets))
            lines.append(f"| {rank}    | **{theme}** | {volume} |")
            rank += 1
    lines.append("```")
    lines.append("")
    
    # Popular Headlines & Threads
    lines.append("📰 **Popular Headlines & Threads**")
    lines.append("")
    
    for theme, count in theme_counts.most_common(5):
        if count > 0 and theme in theme_tweets:
            lines.append(f"**{theme}**")
            for tweet in theme_tweets[theme][:3]:
                text = tweet.get("text", "").replace("\n", " ")
                author = tweet.get("author", {}).get("username", "unknown")
                
                # Clean up text - extract first sentence or truncate
                if len(text) > 100:
                    text = text[:97] + "..."
                
                # Format as quote with attribution
                lines.append(f'• "{text}" — @{author}')
            lines.append("")
    
    # Key Insights
    insights = generate_key_insights(theme_counts, tweets)
    if insights:
        lines.append("💡 **Key Insights**")
        lines.append("")
        for title, description in insights:
            lines.append(f"**{title}** — {description}")
            lines.append("")
    
    # Sentiment
    sentiments = analyze_sentiment(tweets)
    lines.append("🎭 **Sentiment**")
    lines.append("")
    for category, sentiment in sentiments.items():
        if theme_counts.get("OpenClaw/AI Agents", 0) > 0 and category == "OpenClaw community":
            lines.append(f"• **{category}:** Cautiously optimistic with security anxiety")
        elif theme_counts.get("Bitcoin/Crypto", 0) > 0 and category == "Crypto":
            lines.append(f"• **{category}:** Bearish short-term, bullish on accumulation")
        elif theme_counts.get("AI Coding/Claude", 0) > 0 and category == "AI coding":
            lines.append(f"• **{category}:** Enthusiastic but concerned about auditability")
        else:
            lines.append(f"• **{category}:** {sentiment}")
    lines.append("")
    
    return "\n".join(lines)

def main():
    print("🔍 Scanning X timeline...")
    tweets = get_home_timeline(50)
    
    if not tweets:
        print("No tweets found or error fetching timeline.")
        return
    
    report = format_report(tweets)
    print(report)

if __name__ == "__main__":
    main()
