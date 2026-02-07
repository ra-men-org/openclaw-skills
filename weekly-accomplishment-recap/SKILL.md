---
name: weekly-accomplishment-recap
description: Generate a motivating weekly accomplishment summary by aggregating completed tasks, research deliverables, project progress, and system changes from the GTD system. Use when the user requests a weekly review summary, accomplishment recap, or progress report. Trigger during weekly GTD reviews (Sundays 6 PM UTC) or when the user asks for summaries of what they've done across chats/systems.
---

# Weekly Accomplishment Recap

Generate a comprehensive, motivating summary of the user's week by reading from their GTD system, research outputs, and daily notes.

## When to Use This Skill

- Weekly GTD review (scheduled: Sundays 6 PM UTC)
- User asks "what did I accomplish this week?"
- User feels overwhelmed and wants a recap across chats
- User requests a progress summary or "what have I been doing?"

## Output Format

Produce a structured summary with these sections:

```
# 📊 Week of [Date Range] — Accomplishment Recap

## 🎯 Big Picture
[2-3 sentences capturing the theme of the week — major project started, system built, research completed, etc.]

## ✅ Completed This Week

### [Category 1 — e.g., Research, Projects, System Setup]
- [Specific accomplishment with link to deliverable if applicable]
- [Include timestamps for key milestones]

### [Category 2]
- ...

## 📁 Deliverables Created
[List all files, documents, repos created with paths]

## 🟡 In Progress
[Active projects with current phase/status]

## 📥 Inbox Status
[Items captured vs. processed]

## 🎯 Prime Objective Alignment
[How this week's work served the life goal]

## 💡 Insights & Patterns
[What worked well, what to continue, any observations]
```

## Data Sources to Read

Read these sources in order:

1. **GTD Next Actions** (`GTD/01-Next-Actions/next.md`)
   - Look for `[x]` completed tasks
   - Note completion timestamps

2. **GTD Projects** (`GTD/02-Projects/*.md`)
   - Check project statuses
   - Identify newly created projects
   - Note phase transitions

3. **Daily Notes** (`memory/YYYY-MM-DD.md` or `Daily/YYYY-MM-DD.md`)
   - Read all daily notes from the week
   - Extract completed items, decisions, key events

4. **Research Outputs** (`research/` or `GTD/Work/research/`)
   - List all research files created
   - Note topics covered

5. **Inbox** (`GTD/00-Inbox/inbox.md`)
   - Count items captured
   - Note processing status

6. **MEMORY.md**
   - Check for new persistent instructions
   - Note configuration changes

## Tone Guidelines

- **Motivating:** Highlight progress and accomplishments
- **Organized:** Group by theme/category, not chronological
- **Specific:** Include file paths, timestamps, concrete outputs
- **Concise:** Summarize rather than transcribe
- **Affirming:** Acknowledge the work done (combats overwhelm)

## Example Output

See the summary generated on 2026-02-03 for a complete example of format and tone.

## Weekly Review Integration

This skill is designed to be triggered by the weekly GTD review cron job. When invoked during the weekly review:

1. Generate the recap first
2. Present it to the user
3. Then proceed with standard weekly review steps (clear inbox, review projects, etc.)

The recap serves as a **motivating opener** to the weekly review — reminding the user of their progress before planning the next week.
