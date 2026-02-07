#!/usr/bin/env python3
"""
Options Scanner - Matt Giannino's 5-Minute Routine
Scans leveraged ETFs and recommends options trades.
"""

import sys
import json
import requests
import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.expanduser("~/.openclaw/skills/options-scanner/data/trades.db")

def get_open_trades():
    """Get all open trades from database"""
    if not os.path.exists(DB_PATH):
        return []
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, ticker, expiry, strike, contracts, entry_premium, entry_date
            FROM trades 
            WHERE status = 'open'
            ORDER BY entry_date DESC
        ''')
        trades = cursor.fetchall()
        conn.close()
        return trades
    except:
        return []

def print_active_trades():
    """Print active trades with closing advice"""
    trades = get_open_trades()
    
    if not trades:
        return
    
    print()
    print("📊 ACTIVE TRADES — CLOSE AT 50% PROFIT")
    print("=" * 80)
    
    for trade in trades:
        trade_id, ticker, expiry, strike, contracts, entry_premium, entry_date = trade
        
        # Calculate 50% target
        target_premium = entry_premium * 0.5
        
        # Calculate days to expiry (handle various date formats)
        try:
            expiry_dt = datetime.strptime(expiry, "%Y-%m-%d")
        except:
            try:
                expiry_dt = datetime.strptime(expiry.split()[0], "%Y-%m-%d")
            except:
                expiry_dt = datetime.now() + timedelta(days=30)
        days_left = (expiry_dt - datetime.now()).days
        
        # Get current stock price for reference
        stock_data = get_stock_data(ticker)
        current_price = stock_data.get('price', 0)
        
        # Calculate break-even
        break_even = strike - entry_premium
        
        print()
        print(f"🎯 Trade #{trade_id}: {contracts} x {ticker} ${strike:.2f} Put (Expiry: {expiry})")
        print("-" * 80)
        print(f"   Entry Premium:    ${entry_premium:.2f} per share")
        print(f"   50% Profit Target: ${target_premium:.2f} per share")
        print(f"   Current Price:    ${current_price:.2f} (Break-even: ${break_even:.2f})")
        print(f"   Days to Expiry:   {days_left} days")
        print(f"   Max Profit:       ${(entry_premium - target_premium) * 100 * contracts:.2f}")
        print(f"   Max Loss:         ${(strike * 100 * contracts) - (entry_premium * 100 * contracts):.2f}")
        print()
        print("   💡 CLOSING ADVICE:")
        print(f"      • Set GTC 'Buy to Close' order at ${target_premium:.2f}")
        if current_price > break_even:
            print(f"      • Stock is ${current_price - break_even:.2f} ABOVE break-even ✅")
        else:
            print(f"      • Stock is ${break_even - current_price:.2f} BELOW break-even ⚠️")
        print(f"      • If stock drops below ${strike * 0.85:.2f}, consider rolling or taking assignment")
        print()
    
    print("=" * 80)

TICKERS = ["SOXL", "TNA", "TQQQ", "NVDL", "TSLL"]

def get_stock_data(ticker):
    """Fetch stock price and daily change from Yahoo Finance"""
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        
        # Fetch 5 days to get last trading day even if market is closed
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
        
        # Get current/last price
        current_price = meta.get("regularMarketPrice", 0)
        if not current_price:
            # Fallback to last close from historical data
            closes = result["indicators"]["quote"][0]["close"]
            closes = [c for c in closes if c is not None]
            if closes:
                current_price = closes[-1]
        
        # Get previous trading day's close from historical data
        timestamps = result["timestamp"]
        closes = result["indicators"]["quote"][0]["close"]
        
        # Filter out None values and pair with timestamps
        valid_data = [(ts, c) for ts, c in zip(timestamps, closes) if c is not None]
        
        if len(valid_data) >= 2:
            # Sort by timestamp (should already be sorted)
            valid_data.sort(key=lambda x: x[0])
            # Last close is most recent, previous is the one before
            last_close = valid_data[-1][1]
            prev_close = valid_data[-2][1]
            
            # Use last_close as current if current_price is not available or stale
            if not current_price or abs(current_price - last_close) < 0.01:
                current_price = last_close
            
            change_pct = ((current_price - prev_close) / prev_close) * 100
        else:
            # Fallback to meta previousClose
            prev_close = meta.get("previousClose", 0)
            if current_price and prev_close:
                change_pct = ((current_price - prev_close) / prev_close) * 100
            else:
                change_pct = 0
            
        return {
            "ticker": ticker,
            "price": current_price,
            "change_pct": change_pct,
            "prev_close": prev_close
        }
    except Exception as e:
        return {"ticker": ticker, "error": str(e)}

def get_rsi(ticker, period=14):
    """
    Calculate RSI for a ticker using Yahoo Finance data
    Simplified calculation - uses daily closes
    """
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        params = {
            "interval": "1d",
            "range": "3mo",  # Get 3 months for RSI calculation
            "includeAdjustedClose": "true"
        }
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()
        
        closes = data["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        closes = [c for c in closes if c is not None]
        
        if len(closes) < period + 1:
            return 50  # Default neutral if not enough data
        
        # Calculate RSI
        deltas = [closes[i] - closes[i-1] for i in range(1, len(closes))]
        gains = [d if d > 0 else 0 for d in deltas]
        losses = [-d if d < 0 else 0 for d in deltas]
        
        # Use simple average for first RSI
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return round(rsi, 1)
    except Exception as e:
        return 50  # Return neutral on error

def get_vix():
    """Get current VIX level"""
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/^VIX"
        params = {"interval": "1d", "range": "1d"}
        headers = {"User-Agent": "Mozilla/5.0"}
        
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()
        
        return data["chart"]["result"][0]["meta"].get("regularMarketPrice", 20)
    except:
        return None

def calculate_strike(current_price, target_premium_pct=0.05, days_to_expiry=30):
    """
    Calculate recommended strike price for selling put
    Target: 5% premium (annualized ~60%)
    """
    # Simple approximation: strike around 5-10% below current price
    # for 5% premium on 30 DTE options
    
    # Premium ~5% of strike price, so:
    # If we want $X premium, strike = premium / 0.05
    # But this is iterative. Let's use a simpler approach:
    
    # For leveraged ETFs with high IV, ~5-10% OTM gives ~5% premium
    otm_pct = 0.07  # 7% below current price
    strike = current_price * (1 - otm_pct)
    
    # Round to nearest $0.50 or $1 depending on price
    if strike < 10:
        strike = round(strike * 2) / 2  # $0.50 increments
    else:
        strike = round(strike)  # $1 increments
    
    # Calculate actual premium target
    premium_target = strike * target_premium_pct
    
    return {
        "strike": strike,
        "premium_target": round(premium_target, 2),
        "collateral_required": round(strike * 100, 2),  # 100 shares
        "return_pct": round((premium_target / strike) * 100, 1)
    }

def get_expiry_date(days=30):
    """Get expiry date ~30 days out (Friday)"""
    today = datetime.now()
    target = today + timedelta(days=days)
    
    # Find next Friday
    while target.weekday() != 4:  # Friday = 4
        target += timedelta(days=1)
    
    return target.strftime("%Y-%m-%d (%A)")

def scan():
    """Main scanning routine"""
    print("🔍 Options Scanner - Matt Giannino's 5-Minute Routine")
    print("=" * 60)
    print()
    
    # Market Snapshot
    print("📊 Market Snapshot")
    print("-" * 40)
    spy = get_stock_data("SPY")
    btc = get_stock_data("BTC-USD")
    if "error" not in spy:
        emoji = "🟢" if spy["change_pct"] > 0 else "🔴"
        print(f"   {emoji} SPY: ${spy['price']:.2f} ({spy['change_pct']:+.2f}%)")
    if "error" not in btc:
        emoji = "🟢" if btc["change_pct"] > 0 else "🔴"
        print(f"   {emoji} BTC: ${btc['price']:,.0f} ({btc['change_pct']:+.2f}%)")
    print()
    
    # Step 1: Check VIX
    print("📊 Step 1: Market Safety Check")
    vix = get_vix()
    if vix:
        print(f"   VIX Level: {vix:.2f}")
        if vix > 25:
            print("   ⚠️  VIX above 25 - Consider skipping trades today")
        elif vix > 20:
            print("   ⚡ VIX elevated - Be cautious")
        else:
            print("   ✅ VIX normal - Good for trading")
    else:
        print("   ⚠️  Could not fetch VIX")
    print()
    
    # Step 2: Get all tickers data
    print("📈 Step 2: Scanning Tickers (Biggest Losers First)")
    print("-" * 60)
    
    stocks = []
    for ticker in TICKERS:
        data = get_stock_data(ticker)
        if "error" not in data:
            data["rsi"] = get_rsi(ticker)
            stocks.append(data)
    
    # Sort by change % (most negative first)
    stocks.sort(key=lambda x: x["change_pct"])
    
    print(f"{'Ticker':<8} {'Price':>10} {'Change %':>10} {'RSI':>8} {'Status':<15}")
    print("-" * 60)
    
    for s in stocks:
        status = "✅ GOOD" if s["change_pct"] < 0 and 30 <= s["rsi"] <= 60 else "❌ SKIP"
        if s["rsi"] < 30:
            status = "🎯 PERFECT"
        print(f"{s['ticker']:<8} ${s['price']:>9.2f} {s['change_pct']:>9.1f}% {s['rsi']:>8.1f} {status}")
    
    print()
    
    # Step 3: Pick the best ticker
    print("🎯 Step 3: Recommendation")
    print("-" * 60)
    
    # Find best candidate (red day + good RSI)
    best = None
    for s in stocks:
        if s["change_pct"] < 0 and 30 <= s["rsi"] <= 60:
            best = s
            break
    
    if best:
        print(f"   Recommended: {best['ticker']}")
        print(f"   Price: ${best['price']:.2f}")
        print(f"   Down: {best['change_pct']:.1f}% today")
        print(f"   RSI: {best['rsi']:.1f}")
        print()
        
        # Calculate trade details
        trade = calculate_strike(best["price"])
        expiry = get_expiry_date(30)
        
        print("💰 Step 4: Trade Details")
        print("-" * 60)
        print(f"   Action: SELL Cash-Secured Put")
        print(f"   Ticker: {best['ticker']}")
        print(f"   Strike: ${trade['strike']:.2f}")
        print(f"   Expiry: {expiry}")
        print(f"   Premium Target: ${trade['premium_target']:.2f} per contract")
        print(f"   Collateral Required: ${trade['collateral_required']:,.2f}")
        print(f"   Return: {trade['return_pct']:.1f}% in ~30 days")
        print()
        
        print("📋 Step 5: Exit Strategy")
        print("-" * 60)
        print(f"   Set 'Buy to Close' at: ${trade['premium_target'] * 0.5:.2f} (50% profit)")
        print(f"   Expected hold time: 7-9 days")
        print()
        
        print("⚠️  Risk Management:")
        print("   - Max 30% of portfolio per trade")
        print("   - Only trade on RED days")
        print("   - Close at 50% profit, don't hold to expiry")
        
    else:
        print("   ❌ No good setups today")
        print("   Wait for a red day with RSI 30-60")
    
    # Show active trades
    print_active_trades()
    
    print()
    print("=" * 60)
    print("⏰ Total scan time: ~5 minutes")
    print("🦊 Happy trading!")

if __name__ == "__main__":
    scan()
