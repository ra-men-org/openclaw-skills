#!/usr/bin/env python3
"""
Options Trade Tracker - SQLite Database
Tracks options trades with entry, exit, and P&L
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.expanduser("~/.openclaw/skills/options-scanner/data/trades.db")

def init_db():
    """Initialize the trades database"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            expiry DATE NOT NULL,
            strike REAL NOT NULL,
            contracts INTEGER NOT NULL,
            entry_premium REAL NOT NULL,
            entry_date DATE NOT NULL,
            exit_premium REAL,
            exit_date DATE,
            status TEXT DEFAULT 'open',
            pnl REAL,
            pnl_pct REAL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ Database initialized at {DB_PATH}")

def add_trade(ticker, expiry, strike, contracts, entry_premium, entry_date=None, notes=""):
    """Add a new trade"""
    if entry_date is None:
        entry_date = datetime.now().strftime("%Y-%m-%d")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO trades (ticker, expiry, strike, contracts, entry_premium, entry_date, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (ticker, expiry, strike, contracts, entry_premium, entry_date, notes))
    
    conn.commit()
    trade_id = cursor.lastrowid
    conn.close()
    
    print(f"✅ Trade added: {contracts} x {ticker} ${strike} Put @ ${entry_premium:.2f}")
    return trade_id

def close_trade(trade_id, exit_premium, exit_date=None, notes=""):
    """Close an existing trade"""
    if exit_date is None:
        exit_date = datetime.now().strftime("%Y-%m-%d")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get trade details
    cursor.execute('SELECT * FROM trades WHERE id = ?', (trade_id,))
    trade = cursor.fetchone()
    
    if not trade:
        print(f"❌ Trade {trade_id} not found")
        conn.close()
        return
    
    # Calculate P&L
    entry_premium = trade[5]
    contracts = trade[4]
    strike = trade[3]
    
    # P&L = (entry - exit) * 100 * contracts
    pnl = (entry_premium - exit_premium) * 100 * contracts
    pnl_pct = ((entry_premium - exit_premium) / entry_premium) * 100
    
    cursor.execute('''
        UPDATE trades 
        SET exit_premium = ?, exit_date = ?, status = 'closed', pnl = ?, pnl_pct = ?, notes = notes || ' | ' || ?
        WHERE id = ?
    ''', (exit_premium, exit_date, pnl, pnl_pct, notes, trade_id))
    
    conn.commit()
    conn.close()
    
    print(f"✅ Trade {trade_id} closed: P&L ${pnl:.2f} ({pnl_pct:.1f}%)")
    return pnl

def get_open_trades():
    """Get all open trades"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM trades 
        WHERE status = 'open'
        ORDER BY entry_date DESC
    ''')
    
    trades = cursor.fetchall()
    conn.close()
    return trades

def get_trade_summary():
    """Get summary of all trades"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            COUNT(*) as total_trades,
            SUM(CASE WHEN status = 'open' THEN 1 ELSE 0 END) as open_trades,
            SUM(CASE WHEN status = 'closed' THEN 1 ELSE 0 END) as closed_trades,
            SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as winning_trades,
            SUM(CASE WHEN pnl < 0 THEN 1 ELSE 0 END) as losing_trades,
            SUM(pnl) as total_pnl
        FROM trades
    ''')
    
    summary = cursor.fetchone()
    conn.close()
    return summary

def print_open_trades():
    """Print formatted open trades"""
    trades = get_open_trades()
    
    if not trades:
        print("📭 No open trades")
        return
    
    print("\n📊 OPEN TRADES")
    print("-" * 80)
    print(f"{'ID':<4} {'Ticker':<8} {'Expiry':<12} {'Strike':<8} {'Qty':<4} {'Entry':<8} {'50% Target':<10} {'Days Left':<10}")
    print("-" * 80)
    
    for trade in trades:
        trade_id, ticker, expiry, strike, contracts, entry_premium, entry_date, _, _, status, _, _, notes, _ = trade
        
        # Calculate 50% profit target
        target_premium = entry_premium * 0.5
        
        # Calculate days left
        expiry_dt = datetime.strptime(expiry, "%Y-%m-%d")
        days_left = (expiry_dt - datetime.now()).days
        
        print(f"{trade_id:<4} {ticker:<8} {expiry:<12} ${strike:<7.2f} {contracts:<4} ${entry_premium:<7.2f} ${target_premium:<9.2f} {days_left:<10}")
        
        # Closing advice
        print(f"     💡 Close at 50%: ${target_premium:.2f} | Max loss: ${strike * 100 * contracts:.0f}")
    
    print()

def print_trade_summary():
    """Print trade statistics"""
    summary = get_trade_summary()
    total, open_count, closed, winners, losers, pnl = summary
    
    if total == 0:
        print("📊 No trades recorded yet")
        return
    
    win_rate = (winners / closed * 100) if closed > 0 else 0
    
    print("\n📈 TRADE SUMMARY")
    print("-" * 40)
    print(f"Total Trades:    {total}")
    print(f"Open Trades:     {open_count}")
    print(f"Closed Trades:   {closed}")
    print(f"Win Rate:        {win_rate:.1f}%")
    print(f"Total P&L:       ${pnl:.2f}" if pnl else "Total P&L:       $0.00")
    print()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 trades_db.py init                          # Initialize database")
        print("  python3 trades_db.py add <ticker> <expiry> <strike> <contracts> <premium> [notes]")
        print("  python3 trades_db.py close <trade_id> <exit_premium> [notes]")
        print("  python3 trades_db.py list                          # List open trades")
        print("  python3 trades_db.py summary                       # Show summary")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "init":
        init_db()
    elif cmd == "add":
        if len(sys.argv) < 7:
            print("Usage: python3 trades_db.py add <ticker> <expiry> <strike> <contracts> <premium> [notes]")
            sys.exit(1)
        ticker, expiry, strike, contracts, premium = sys.argv[2:7]
        notes = sys.argv[7] if len(sys.argv) > 7 else ""
        add_trade(ticker, expiry, float(strike), int(contracts), float(premium), notes=notes)
    elif cmd == "close":
        if len(sys.argv) < 4:
            print("Usage: python3 trades_db.py close <trade_id> <exit_premium> [notes]")
            sys.exit(1)
        trade_id, exit_premium = sys.argv[2:4]
        notes = sys.argv[4] if len(sys.argv) > 4 else ""
        close_trade(int(trade_id), float(exit_premium), notes=notes)
    elif cmd == "list":
        print_open_trades()
    elif cmd == "summary":
        print_trade_summary()
    else:
        print(f"Unknown command: {cmd}")
