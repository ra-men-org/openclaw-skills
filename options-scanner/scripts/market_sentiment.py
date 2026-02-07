#!/usr/bin/env python3
"""
Market Sentiment Report - Daily Market Overview + X Fintwit Scan
Fetches SPY, VIX, NQ, DOW data and scans X finance community sentiment
"""

import requests
import json
from datetime import datetime, timedelta

# Market tickers to track
MARKET_TICKERS = {
    "SPY": "S&P 500 ETF",
    "QQQ": "Nasdaq 100 ETF", 
    "DIA": "Dow Jones ETF",
    "IWM": "Russell 2000 ETF",
    "^VIX": "VIX Fear Index",
    "^TNX": "10Y Treasury Yield",
    "GLD": "Gold ETF",
    "USO": "Oil ETF",
    "BTC-USD": "Bitcoin",
    "ETH-USD": "Ethereum"
}

def get_market_data(symbol):
    """Fetch market data from Yahoo Finance"""
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        params = {
            "interval": "1d",
            "range": "5d",
            "includeAdjustedClose": "true"
        }
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()
        
        result = data["chart"]["result"][0]
        meta = result["meta"]
        
        # Get price data
        current_price = meta.get("regularMarketPrice", 0)
        
        # Get historical closes
        timestamps = result["timestamp"]
        closes = result["indicators"]["quote"][0]["close"]
        valid_data = [(ts, c) for ts, c in zip(timestamps, closes) if c is not None]
        
        if len(valid_data) >= 2:
            valid_data.sort(key=lambda x: x[0])
            last_close = valid_data[-1][1]
            prev_close = valid_data[-2][1]
            
            if not current_price:
                current_price = last_close
            
            change_pct = ((current_price - prev_close) / prev_close) * 100
            change_abs = current_price - prev_close
        else:
            prev_close = meta.get("previousClose", 0)
            if current_price and prev_close:
                change_pct = ((current_price - prev_close) / prev_close) * 100
                change_abs = current_price - prev_close
            else:
                change_pct = 0
                change_abs = 0
        
        # Get 20-day SMA for trend
        if len(valid_data) >= 20:
            closes_20 = [c for ts, c in valid_data[-20:]]
            sma_20 = sum(closes_20) / len(closes_20)
            vs_sma = ((current_price - sma_20) / sma_20) * 100
        else:
            sma_20 = current_price
            vs_sma = 0
        
        return {
            "symbol": symbol,
            "price": current_price,
            "change_pct": change_pct,
            "change_abs": change_abs,
            "prev_close": prev_close,
            "vs_sma20": vs_sma,
            "trend": "ABOVE" if current_price > sma_20 else "BELOW"
        }
    except Exception as e:
        return {"symbol": symbol, "error": str(e)}

def get_vix_term_structure():
    """Get VIX term structure for sentiment"""
    try:
        # VIX (front month), VIX3M, VIX6M, VIX1Y
        vix_symbols = ["^VIX", "^VIX3M", "^VIX6M"]
        vix_data = {}
        
        for symbol in vix_symbols:
            data = get_market_data(symbol)
            if "error" not in data:
                vix_data[symbol] = data
        
        # Calculate contango/backwardation
        if "^VIX" in vix_data and "^VIX3M" in vix_data:
            spread = vix_data["^VIX3M"]["price"] - vix_data["^VIX"]["price"]
            vix_data["term_structure"] = "CONTANGO" if spread > 0 else "BACKWARDATION"
            vix_data["spread"] = spread
        
        return vix_data
    except:
        return {}

def calculate_breadth():
    """Calculate market breadth indicators"""
    try:
        # NYSE Advance/Decline
        url = "https://query1.finance.yahoo.com/v8/finance/chart/^NYA"
        params = {"interval": "1d", "range": "1d"}
        headers = {"User-Agent": "Mozilla/5.0"}
        
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()
        
        # This is simplified - real breadth needs advancers/decliners data
        return {"status": "Available via premium data feed"}
    except:
        return {"status": "Data unavailable"}

FINTWIT_ACCOUNTS = [
    "DeItaone",           # Walter Bloomberg - breaking news
    "FirstSquawk",        # First Squawk - macro headlines  
    "unusual_whales",     # Options flow & unusual activity
    "OptionsAction",      # Options analysis
    "FintwitNews",        # General fintwit news
    "StockMKTNewz",       # Market news
    "Mr_Derivatives",     # Derivatives/options
    "CheddarFlow",        # Unusual options flow
    "SwingMaster",        # Swing trading ideas
    "CryptoKaleo",        # Crypto markets
]

def scan_fintwit_sentiment():
    """
    Scan X fintwit community for sentiment using bird CLI
    Samples multiple accounts and extracts key talking points
    """
    try:
        import subprocess
        import re
        
        all_tweets = []
        
        # Sample from fintwit accounts (rotate through them)
        import random
        sample_accounts = random.sample(FINTWIT_ACCOUNTS, min(6, len(FINTWIT_ACCOUNTS)))
        
        for account in sample_accounts:
            try:
                result = subprocess.run(
                    ["bird", "user-tweets", account, "-n", "2"],
                    capture_output=True,
                    text=True,
                    timeout=15
                )
                if result.returncode == 0:
                    # Clean up tweet text - remove URLs, mentions, newlines
                    tweet_text = result.stdout
                    # Extract just the tweet content (before the metadata)
                    lines = tweet_text.split('\n')
                    content_lines = []
                    for line in lines:
                        if line.startswith('@') or line.startswith('📅') or line.startswith('🔗') or line.startswith('🖼️') or line.startswith('─'):
                            continue
                        if line.strip():
                            content_lines.append(line.strip())
                    
                    if content_lines:
                        clean_text = ' '.join(content_lines)[:300]
                        all_tweets.append(f"@{account}: {clean_text}")
            except Exception as e:
                continue
        
        if not all_tweets:
            return {
                "status": "no_data",
                "talking_points": [],
                "sentiment": "neutral",
                "analysis": [],
                "note": "Could not fetch fintwit data"
            }
        
        # Extract key themes/talking points
        talking_points = extract_talking_points(all_tweets)
        
        # Simple sentiment based on keywords
        sentiment = analyze_sentiment(all_tweets)
        
        # Get market data for context
        market_data = {
            'SPY': get_market_data('SPY'),
            'VIX': get_market_data('^VIX')
        }
        
        # Analyze talking points with market context
        analysis = analyze_talking_points(talking_points, all_tweets, market_data)
        
        return {
            "status": "active",
            "sampled_accounts": sample_accounts,
            "talking_points": talking_points,
            "sentiment": sentiment,
            "analysis": analysis,
            "raw_count": len(all_tweets)
        }
            
    except Exception as e:
        return {
            "status": "error",
            "talking_points": [],
            "sentiment": "neutral",
            "note": f"Fintwit scan error: {str(e)}"
        }

def extract_talking_points(tweets):
    """Extract key talking points from tweets"""
    talking_points = []
    
    # Keywords to watch for
    themes = {
        "earnings": ["earnings", "revenue", "profit", "beat", "miss", "guidance"],
        "macro": ["fed", "rates", "inflation", "cpi", "ppi", "jobs", "nfp", "gdp"],
        "geopolitical": ["iran", "china", "russia", "war", "sanctions", "trade"],
        "crypto": ["bitcoin", "btc", "ethereum", "eth", "crypto"],
        "magnificent7": ["aapl", "msft", "goog", "amzn", "meta", "nvda", "tsla"],
        "sectors": ["tech", "energy", "financials", "healthcare", "utilities"],
        "sentiment": ["bullish", "bearish", "crash", "rally", "correction", "bubble"],
        "flow": ["calls", "puts", "unusual", "whales", "gamma", "dealer"]
    }
    
    tweet_text = ' '.join(tweets).lower()
    
    for theme, keywords in themes.items():
        for keyword in keywords:
            if keyword in tweet_text:
                talking_points.append(theme.replace('_', ' ').title())
                break
    
    # Remove duplicates while preserving order
    seen = set()
    unique_points = []
    for point in talking_points:
        if point not in seen:
            seen.add(point)
            unique_points.append(point)
    
    return unique_points[:5]  # Top 5 themes

def analyze_talking_points(talking_points, tweets, market_data):
    """Provide thoughtful analysis of talking points with trading implications"""
    analysis = []
    tweet_text = ' '.join(tweets).lower()
    
    # Get market context
    spy = market_data.get('SPY', {})
    vix = market_data.get('VIX', {})
    spy_change = spy.get('change_pct', 0) if isinstance(spy, dict) else 0
    vix_level = vix.get('price', 20) if isinstance(vix, dict) else 20
    
    for point in talking_points:
        if point == "Earnings":
            if "beat" in tweet_text and "miss" not in tweet_text:
                analysis.append("📈 Earnings season showing resilience with more beats than misses. This could support a bounce if macro stabilizes.")
            elif "miss" in tweet_text:
                analysis.append("⚠️ Earnings misses dominating conversation. Expect increased volatility as guidance gets revised down.")
            else:
                analysis.append("📊 Earnings in focus. Watch for guidance cuts that could drag sectors lower.")
                
        elif point == "Macro":
            if vix_level > 20:
                analysis.append("🔴 Macro uncertainty elevated. Fed policy uncertainty keeping VIX bid. Defensive positioning warranted.")
            else:
                analysis.append("🟡 Macro data being digested. If inflation cools, could see relief rally. Watch CPI/PPI prints.")
                
        elif point == "Geopolitical":
            if "iran" in tweet_text or "war" in tweet_text:
                analysis.append("🛢️ Geopolitical tension (Iran) driving oil/energy names. Could spike volatility if escalates. Energy sector may outperform on risk-off.")
            else:
                analysis.append("🌐 Geopolitical risks simmering. Any escalation could cause risk-off flows into USD, Treasuries, Gold.")
                
        elif point == "Magnificent7":
            if spy_change < -1:
                analysis.append("📉 Mag 7 under pressure. When these leaders break down, broad market follows. Watch for failed bounces as sell signals.")
            else:
                analysis.append("🔍 Mag 7 diverging from broad market. If they hold while IWM breaks down, could indicate rotation not collapse.")
                
        elif point == "Flow":
            if "calls" in tweet_text and spy_change < 0:
                analysis.append("🎯 Options flow showing call buying into weakness. Could be dip buyers or hedges. Watch for gamma squeeze potential if VIX drops.")
            elif "puts" in tweet_text:
                analysis.append("🛡️ Put flow elevated. Market hedging downside. This can actually be bullish contrarian signal if extreme.")
            else:
                analysis.append("📊 Unusual options activity detected. Smart money positioning. Note the strikes/expirations for key levels.")
                
        elif point == "Crypto":
            if spy_change < 0:
                analysis.append("₿ Crypto correlating with risk assets. If BTC holds $70k while stocks drop, could signal crypto decoupling.")
            else:
                analysis.append("🚀 Crypto momentum building. Risk-on sentiment spillover possible into tech/growth names.")
                
        elif point == "Sectors":
            analysis.append("🔄 Sector rotation evident. Money moving to defensive sectors (utilities, staples) suggests institutional risk-off positioning.")
            
        elif point == "Sentiment":
            if "bearish" in tweet_text or "crash" in tweet_text:
                analysis.append("😰 Sentiment turning bearish. Contrarians take note: extreme bearishness often marks bottoms. Watch for capitulation volume.")
            elif "bullish" in tweet_text:
                analysis.append("🐂 Bullish sentiment persistent. Caution if diverging from price action (bullish on lower highs = retail bag holders).")
    
    if not analysis:
        analysis.append("📋 No dominant narratives detected. Market in consolidation phase — range-bound strategies favored.")
    
    return analysis

def analyze_sentiment(tweets):
    """Simple sentiment analysis based on keywords"""
    tweet_text = ' '.join(tweets).lower()
    
    bullish_words = ['bullish', 'rally', 'moon', 'pump', 'breakout', ' ATH', 'all time high', 
                     'strong', 'beat', 'growth', 'buy', 'long', 'calls']
    bearish_words = ['bearish', 'crash', 'dump', 'recession', 'bear market', 'weak', 
                     'miss', 'sell', 'short', 'puts', 'correction']
    
    bullish_score = sum(1 for word in bullish_words if word in tweet_text)
    bearish_score = sum(1 for word in bearish_words if word in tweet_text)
    
    if bullish_score > bearish_score * 1.5:
        return "Bullish 🟢"
    elif bearish_score > bullish_score * 1.5:
        return "Bearish 🔴"
    elif bullish_score > bearish_score:
        return "Cautiously Bullish 🟡"
    elif bearish_score > bullish_score:
        return "Cautious 🟡"
    else:
        return "Mixed ⚪"

def get_sector_performance():
    """Get sector ETF performance"""
    sectors = {
        "XLK": "Technology",
        "XLF": "Financials",
        "XLE": "Energy",
        "XLI": "Industrials",
        "XLP": "Consumer Staples",
        "XLY": "Consumer Discretionary",
        "XLB": "Materials",
        "XLU": "Utilities",
        "XLRE": "Real Estate",
        "XBI": "Biotech"
    }
    
    sector_data = []
    for symbol, name in sectors.items():
        data = get_market_data(symbol)
        if "error" not in data:
            sector_data.append({
                "symbol": symbol,
                "name": name,
                "change_pct": data["change_pct"]
            })
    
    # Sort by performance
    sector_data.sort(key=lambda x: x["change_pct"], reverse=True)
    return sector_data

def generate_market_sentiment():
    """Generate overall market sentiment score"""
    spy = get_market_data("SPY")
    vix = get_market_data("^VIX")
    qqq = get_market_data("QQQ")
    
    sentiment_score = 0
    factors = []
    
    # SPY trend
    if "error" not in spy:
        if spy["change_pct"] > 1:
            sentiment_score += 2
            factors.append("SPY up >1%")
        elif spy["change_pct"] > 0:
            sentiment_score += 1
            factors.append("SPY positive")
        elif spy["change_pct"] < -1:
            sentiment_score -= 2
            factors.append("SPY down >1%")
        else:
            sentiment_score -= 1
            factors.append("SPY negative")
        
        if spy.get("trend") == "ABOVE":
            sentiment_score += 1
            factors.append("SPY above 20SMA")
        else:
            sentiment_score -= 1
            factors.append("SPY below 20SMA")
    
    # VIX level
    if "error" not in vix:
        if vix["price"] < 15:
            sentiment_score += 2
            factors.append("VIX low (<15)")
        elif vix["price"] < 20:
            sentiment_score += 1
            factors.append("VIX normal")
        elif vix["price"] < 25:
            sentiment_score -= 1
            factors.append("VIX elevated")
        else:
            sentiment_score -= 2
            factors.append("VIX high (>25)")
    
    # QQQ vs SPY (growth vs value)
    if "error" not in qqq and "error" not in spy:
        if qqq["change_pct"] > spy["change_pct"]:
            sentiment_score += 1
            factors.append("Growth leading")
        else:
            sentiment_score -= 1
            factors.append("Value/defensive leading")
    
    # Determine overall sentiment
    if sentiment_score >= 3:
        sentiment = "BULLISH 🟢"
    elif sentiment_score >= 1:
        sentiment = "CAUTIOUSLY BULLISH 🟡"
    elif sentiment_score >= -1:
        sentiment = "NEUTRAL ⚪"
    elif sentiment_score >= -3:
        sentiment = "CAUTIOUS 🔴"
    else:
        sentiment = "BEARISH 🔴"
    
    return {
        "score": sentiment_score,
        "sentiment": sentiment,
        "factors": factors
    }

def format_market_report():
    """Generate formatted market report"""
    lines = []
    
    lines.append("📊 DAILY MARKET SENTIMENT REPORT")
    lines.append("=" * 60)
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")
    
    # Market Sentiment
    sentiment = generate_market_sentiment()
    lines.append("🎯 MARKET SENTIMENT")
    lines.append("-" * 60)
    lines.append(f"   Overall: {sentiment['sentiment']}")
    lines.append(f"   Score: {sentiment['score']}/+8")
    lines.append("")
    lines.append("   Key Factors:")
    for factor in sentiment['factors']:
        lines.append(f"   • {factor}")
    lines.append("")
    
    # Major Indices
    lines.append("📈 MAJOR INDICES")
    lines.append("-" * 60)
    
    indices = ["SPY", "QQQ", "DIA", "IWM", "BTC-USD"]
    index_names = {"SPY": "S&P 500", "QQQ": "Nasdaq", "DIA": "Dow", "IWM": "Russell", "BTC-USD": "BTC"}
    for symbol in indices:
        data = get_market_data(symbol)
        if "error" not in data:
            emoji = "🟢" if data["change_pct"] > 0 else "🔴"
            name = index_names.get(symbol, symbol)
            if symbol == "BTC-USD":
                lines.append(f"   {emoji} {name:5} ${data['price']:>8,.0f} {data['change_pct']:>+6.2f}%")
            else:
                lines.append(f"   {emoji} {name:5} ${data['price']:>8.2f} {data['change_pct']:>+6.2f}%")
    lines.append("")
    
    # Fear & Greed Indicators
    lines.append("😰 FEAR & GREED INDICATORS")
    lines.append("-" * 60)
    
    vix_data = get_vix_term_structure()
    if "^VIX" in vix_data:
        vix = vix_data["^VIX"]
        vix_emoji = "🟢" if vix["price"] < 20 else "🟡" if vix["price"] < 25 else "🔴"
        lines.append(f"   {vix_emoji} VIX: {vix['price']:.2f} ({vix['change_pct']:+.2f}%)")
        
        if "term_structure" in vix_data:
            ts_emoji = "🟢" if vix_data["term_structure"] == "CONTANGO" else "🔴"
            lines.append(f"   {ts_emoji} VIX Term: {vix_data['term_structure']} (spread: {vix_data['spread']:.2f})")
    
    # Treasury yields
    tnx = get_market_data("^TNX")
    if "error" not in tnx:
        lines.append(f"   📊 10Y Yield: {tnx['price']:.2f}% ({tnx['change_pct']:+.2f}%)")
    
    lines.append("")
    
    # Sector Performance
    lines.append("🏭 SECTOR PERFORMANCE (Top 5)")
    lines.append("-" * 60)
    
    sectors = get_sector_performance()
    for sector in sectors[:5]:
        emoji = "🟢" if sector["change_pct"] > 0 else "🔴"
        lines.append(f"   {emoji} {sector['symbol']:5} {sector['name']:<20} {sector['change_pct']:>+6.2f}%")
    lines.append("")
    
    # Crypto
    lines.append("₿ CRYPTO")
    lines.append("-" * 60)
    
    for symbol in ["BTC-USD", "ETH-USD"]:
        data = get_market_data(symbol)
        if "error" not in data:
            emoji = "🟢" if data["change_pct"] > 0 else "🔴"
            name = "BTC" if symbol == "BTC-USD" else "ETH"
            lines.append(f"   {emoji} {name}: ${data['price']:,.0f} ({data['change_pct']:+.2f}%)")
    lines.append("")
    
    # Commodities
    lines.append("🛢️  COMMODITIES")
    lines.append("-" * 60)
    
    for symbol in ["GLD", "USO"]:
        data = get_market_data(symbol)
        if "error" not in data:
            emoji = "🟢" if data["change_pct"] > 0 else "🔴"
            name = "Gold" if symbol == "GLD" else "Oil"
            lines.append(f"   {emoji} {name}: ${data['price']:.2f} ({data['change_pct']:+.2f}%)")
    lines.append("")
    
    # Fintwit Scan
    lines.append("🐦 FINTWIT SENTIMENT SCAN")
    lines.append("-" * 60)
    
    fintwit = scan_fintwit_sentiment()
    if fintwit["status"] == "active":
        lines.append(f"   Sentiment: {fintwit['sentiment']}")
        lines.append(f"   Sampled: {', '.join(['@' + a for a in fintwit['sampled_accounts']])}")
        lines.append("")
        
        if fintwit['talking_points']:
            lines.append("   📌 Key Talking Points:")
            for point in fintwit['talking_points']:
                lines.append(f"      • {point}")
        else:
            lines.append("   📌 No dominant themes detected")
        
        # Add thoughtful analysis
        if fintwit.get('analysis'):
            lines.append("")
            lines.append("   🧠 ANALYSIS:")
            for insight in fintwit['analysis']:
                lines.append(f"      {insight}")
            
    elif fintwit["status"] == "no_data":
        lines.append("   ⚠️  Could not fetch fintwit data")
        lines.append(f"   Accounts monitored: {', '.join(['@' + a for a in FINTWIT_ACCOUNTS[:5]])}...")
    else:
        lines.append(f"   ⚠️  {fintwit.get('note', 'Scan unavailable')}")
    
    lines.append("")
    lines.append("=" * 60)
    lines.append("💡 TRADING IMPLICATIONS")
    lines.append("-" * 60)
    
    # Generate implications based on sentiment
    if sentiment['score'] >= 3:
        lines.append("   • Strong bullish sentiment — consider scaling into positions")
        lines.append("   • Watch for overbought conditions on individual names")
        lines.append("   • Good environment for selling puts on red days")
    elif sentiment['score'] >= 1:
        lines.append("   • Cautiously bullish — selective entries")
        lines.append("   • Focus on high-conviction setups")
        lines.append("   • Maintain some cash for dips")
    elif sentiment['score'] >= -1:
        lines.append("   • Neutral conditions — wait for clear direction")
        lines.append("   • Reduce position sizes")
        lines.append("   • Watch VIX for expansion")
    else:
        lines.append("   • Defensive posture — raise cash")
        lines.append("   • Consider hedges or reducing exposure")
        lines.append("   • Wait for VIX spike to sell premium")
    
    lines.append("")
    lines.append("=" * 60)
    
    return "\n".join(lines)

def main():
    """Generate and print market report"""
    report = format_market_report()
    print(report)
    return report

if __name__ == "__main__":
    main()
