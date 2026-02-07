#!/usr/bin/env python3
"""
Weekly Accomplishment Recap Generator
Aggregates completed tasks, projects, and deliverables from GTD system.
"""

import os
import re
import glob
from datetime import datetime, timedelta
from pathlib import Path

def find_gtd_base():
    """Find GTD base directory."""
    paths = [
        os.path.expanduser("~/obsidian-notes/GTD"),
        os.path.expanduser("~/.openclaw/workspace/GTD"),
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return None

def find_memory_dir():
    """Find memory/daily notes directory."""
    paths = [
        os.path.expanduser("~/.openclaw/workspace/memory"),
        os.path.expanduser("~/obsidian-notes/Daily"),
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return None

def find_research_dir():
    """Find research outputs directory."""
    paths = [
        os.path.expanduser("~/.openclaw/workspace/research"),
        os.path.expanduser("~/obsidian-notes/GTD/Work/research"),
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return None

def get_week_range(date=None):
    """Get start and end of week (Sunday to Saturday)."""
    if date is None:
        date = datetime.now()
    # Find Sunday (start of week)
    sunday = date - timedelta(days=date.weekday() + 1 if date.weekday() != 6 else 0)
    saturday = sunday + timedelta(days=6)
    return sunday, saturday

def read_file(filepath):
    """Read file contents."""
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except Exception as e:
        return f"Error reading {filepath}: {e}"

def extract_completed_tasks(content):
    """Extract completed tasks from markdown content."""
    completed = []
    # Match - [x] or * [x] tasks
    pattern = r'[-*]\s*\[x\]\s*(.+?)(?=\n[-*]\s*\[|\n\n|\Z)'
    matches = re.findall(pattern, content, re.DOTALL)
    for match in matches:
        # Clean up whitespace
        task = ' '.join(match.split())
        completed.append(task)
    return completed

def extract_created_projects(content):
    """Extract project names from content."""
    projects = []
    # Look for project headers
    pattern = r'#+\s+Project:\s*(.+?)(?=\n|$)'
    matches = re.findall(pattern, content, re.IGNORECASE)
    for match in matches:
        projects.append(match.strip())
    return projects

def get_files_created_this_week(directory, week_start):
    """Get files created/modified this week."""
    if not directory or not os.path.exists(directory):
        return []
    
    files = []
    week_start_ts = week_start.timestamp()
    
    for filepath in glob.glob(os.path.join(directory, '**/*'), recursive=True):
        if os.path.isfile(filepath):
            try:
                mtime = os.path.getmtime(filepath)
                if mtime >= week_start_ts:
                    files.append({
                        'path': filepath,
                        'name': os.path.basename(filepath),
                        'modified': datetime.fromtimestamp(mtime)
                    })
            except Exception:
                pass
    
    return sorted(files, key=lambda x: x['modified'])

def generate_recap():
    """Generate the weekly accomplishment recap."""
    gtd_base = find_gtd_base()
    memory_dir = find_memory_dir()
    research_dir = find_research_dir()
    
    week_start, week_end = get_week_range()
    week_range_str = f"{week_start.strftime('%b %d')} – {week_end.strftime('%b %d, %Y')}"
    
    output = [f"# 📊 Week of {week_range_str} — Accomplishment Recap\n"]
    
    # Big Picture placeholder
    output.append("## 🎯 Big Picture\n")
    output.append("[To be filled based on week's theme]\n")
    
    # Completed tasks
    output.append("## ✅ Completed This Week\n")
    
    completed_tasks = []
    if gtd_base:
        next_actions = os.path.join(gtd_base, '01-Next-Actions', 'next.md')
        if os.path.exists(next_actions):
            content = read_file(next_actions)
            completed_tasks = extract_completed_tasks(content)
    
    if completed_tasks:
        for task in completed_tasks[:20]:  # Limit to 20
            output.append(f"- {task}")
        output.append("")
    else:
        output.append("- No completed tasks recorded this week\n")
    
    # Research deliverables
    output.append("## 📁 Deliverables Created\n")
    
    deliverables = []
    if research_dir:
        files = get_files_created_this_week(research_dir, week_start)
        for f in files:
            deliverables.append(f['name'])
    
    if deliverables:
        for d in deliverables:
            output.append(f"- {d}")
        output.append("")
    else:
        output.append("- No new deliverables this week\n")
    
    # In Progress
    output.append("## 🟡 In Progress\n")
    if gtd_base:
        projects_dir = os.path.join(gtd_base, '02-Projects')
        if os.path.exists(projects_dir):
            for proj_file in glob.glob(os.path.join(projects_dir, '*.md')):
                content = read_file(proj_file)
                if '🟡' in content or 'Active' in content:
                    proj_name = os.path.basename(proj_file).replace('.md', '')
                    output.append(f"- {proj_name}")
    output.append("")
    
    output.append("## 💡 Insights & Patterns\n")
    output.append("[To be filled based on week's work]\n")
    
    return "\n".join(output)

if __name__ == '__main__':
    print(generate_recap())
