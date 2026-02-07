---
name: options-scanner
description: Automated options trading scanner based on Matt Giannino's "Boring 5-Minute Routine". Scans leveraged ETFs (SOXL, TNA, TQQQ, NVDL, TSLL), calculates RSI, identifies the best ticker to trade, and recommends strike prices and expiry dates for selling cash-secured puts. Use when the user wants to run a daily options scan, find trading opportunities, or automate their options trading routine.
---

# Options Scanner Skill

Automates Matt Giannino's "Boring 5-Minute Routine" for selling options on leveraged ETFs.

## What It Does

1. **Market Safety Check** - Checks VIX level (skip if > 25)
2. **Scans 5 Tickers** - SOXL, TNA, TQQQ, NVDL, TSLL (sorted by biggest losers)
3. **Calculates RSI** - For each ticker to find optimal entry
4. **Recommends Trade** - Best ticker, strike price, premium target
5. **Exit Strategy** - 50% profit target, ~7-9 day hold

## The 5 Tickers

- **SOXL** - 3x Semiconductor Bull
- **TNA** - 3x Small Cap Bull  
- **TQQQ** - 3x Nasdaq Bull
- **NVDL** - 2x NVIDIA Bull
- **TSLL** - 2x Tesla Bull

## Usage

### Run the Scanner

```bash
python3 /home/ubuntu/.openclaw/skills/options-scanner/scripts/scan.py
```

### Schedule Daily (Cron)

The scanner automatically sends results to Telegram (chat: `-1003765741494`).

**Schedule (NZT → US Market Days):**
- **Tuesday-Saturday 9:30 AM NZT** = Monday-Friday US market days
- This captures US market activity during trading hours

**Current cron config:**
```
30 9 * * 2-6 Pacific/Auckland
```

**Using OpenClaw's cron:**
```bash
openclaw cron add --name "daily-options-scan" --schedule "30 9 * * 2-6" --timezone "Pacific/Auckland" --command "python3 /home/ubuntu/.openclaw/skills/options-scanner/scripts/scan.py"
```

Results are printed to stdout AND sent to the configured Telegram chat.

## Output Format

```
🔍 Options Scanner - Matt Giannino's 5-Minute Routine
============================================================

📊 Step 1: Market Safety Check
   VIX Level: 18.50
   ✅ VIX normal - Good for trading

📈 Step 2: Scanning Tickers (Biggest Losers First)
------------------------------------------------------------
Ticker        Price    Change %      RSI Status         
------------------------------------------------------------
NVDL        $45.23      -2.4%     48.2 ✅ GOOD       
SOXL        $32.15      -1.8%     52.1 ✅ GOOD       
TQQQ        $78.90      -1.2%     55.0 ✅ GOOD       
TNA         $56.40      -0.6%     58.3 ✅ GOOD       
TSLL        $12.80      +0.5%     62.0 ❌ SKIP       

🎯 Step 3: Recommendation
------------------------------------------------------------
   Recommended: NVDL
   Price: $45.23
   Down: -2.4% today
   RSI: 48.2

💰 Step 4: Trade Details
------------------------------------------------------------
   Action: SELL Cash-Secured Put
   Ticker: NVDL
   Strike: $42.00
   Expiry: 2025-03-07 (Friday)
   Premium Target: $210.00 per contract
   Collateral Required: $4,200.00
   Return: 5.0% in ~30 days

📋 Step 5: Exit Strategy
------------------------------------------------------------
   Set 'Buy to Close' at: $105.00 (50% profit)
   Expected hold time: 7-9 days

⚠️  Risk Management:
   - Max 30% of portfolio per trade
   - Only trade on RED days
   - Close at 50% profit, don't hold to expiry
```

## The Strategy Rules

### Entry Criteria
- ✅ Ticker must be RED (negative daily change)
- ✅ RSI between 30-60 (below 30 is perfect)
- ✅ VIX under 25
- ✅ Only trade the 5 specified tickers

### Trade Setup
- Sell cash-secured put, 30 DTE
- Strike ~7% below current price
- Target: 5% premium (strike × 0.05)
- Collateral: Strike × 100 shares

### Exit Strategy
- Set GTC "Buy to Close" at 50% of premium
- Average hold: 7-9 days (not 30!)
- Don't hold to expiration
- If assigned: Sell covered calls

### Risk Management
- Max 30% of account per position
- Only trade on red days
- Skip if VIX > 25 or major economic events
- Always set the 50% exit immediately

## Math Behind the Strategy

**5% in 30 days = 60% annualized**
**But:** Average hold is only 7-9 days

- 30 days ÷ 8 days = 3.75 trades/month
- 3.75 × 5% = 18.75% monthly
- Compounded: ~189% annually

**How it works:**
- Time decay (theta) works FOR you as a seller
- Collect premium while waiting
- Close early at 50% profit
- Reinvest capital faster

## Why These 5 Tickers?

**Leveraged ETFs advantages:**
- Higher premiums (2-3x regular stocks)
- Built-in diversification (not single-company risk)
- High liquidity (easy entry/exit)
- Recover faster (leverage works both ways)

## Common Mistakes to Avoid

❌ Trading on green days  
❌ Using >30% of account per trade  
❌ Not setting the 50% exit  
❌ Holding to expiration  
❌ Trading during FOMC/major news  

✅ Only trade RED days  
✅ Set exits immediately  
✅ Take 50% profit and redeploy  
✅ Be boring, be consistent  

## Files

- `scripts/scan.py` - Main scanner script

## Dependencies

- Python 3
- requests library (`pip install requests`)
- Internet connection (fetches live data from Yahoo Finance)

## Disclaimer

This is for educational purposes. Options trading involves risk. Past performance doesn't guarantee future results. Always do your own research and understand the risks before trading.
