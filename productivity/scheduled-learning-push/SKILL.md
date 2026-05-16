---
name: scheduled-learning-push
description: "Set up scheduled daily learning content pushes: progressive curriculum, cloud document sync, cron-based delivery."
triggers:
  - "学习计划"
  - "每日推送"
  - "定时学习"
  - "learning plan"
  - "daily push"
  - "课程推送"
  - "量化学习"
tags: [learning, cron, feishu, curriculum, scheduled, education]
platforms: [linux, macos, windows]
---

# Scheduled Learning Push

Generate and deliver progressive learning content on a daily schedule, with content synced to a cloud document.

## When to Use

- User wants a structured daily learning curriculum
- User wants content pushed at specific times
- User wants content saved to a cloud document (Feishu, Notion, etc.)
- User wants progressive difficulty (each day builds on the previous)

## Architecture

```
Cron Job (daily) → Read document → Calculate current day → Generate content → Push + Write to doc
```

## Step-by-Step Setup

### 1. Determine Curriculum Structure

Ask user or infer:
- **Start date**: When does the course begin?
- **Total days**: How many days total?
- **Topic progression**: What's the learning path?
- **Push time**: When should content arrive? (User preference: evening > morning)

### 2. Create the Cron Job

```python
cronjob(action='create',
    name='<Topic>每日学习推送',
    schedule='0 20 * * *',  # Evening preferred (user-specific)
    prompt="""You are a learning assistant for <TOPIC>. Steps:

1. Read the cloud document <DOC_TOKEN> to get existing content.
2. Calculate today's day number: Day = (today - start_date) + 1
3. Check if Day N content already exists in document.
4. If exists, skip. If not, generate new content that:
   - Is more advanced than Day N-1
   - Follows the curriculum path
   - Includes: title, key concepts, code/examples, exercises, tomorrow preview
5. Push the content to the user.
6. Append the content to the cloud document.

Format: Chinese, Markdown, clear structure."""
)
```

### 3. Content Generation Rules

Each day's content MUST:
- **Build on previous day**: Never repeat or go backwards in difficulty
- **Follow curriculum path**: Stick to the planned topic sequence
- **Include exercises**: Practice problems for reinforcement
- **Preview tomorrow**: Create anticipation and continuity
- **Match document style**: Consistent formatting with existing content

### 4. Document Sync

After generating content, write it to the cloud document:
- For Feishu: Use `feishu_doc_read` (comment context) or SDK workaround
- Preserve existing content (append only)
- Match the document's existing structure and formatting

### 5. Catch-up Logic

If user misses a day:
- Check document for the latest completed day
- Generate the next day's content (don't skip)
- Optionally push multiple days if requested

## Pitfalls

1. **Don't restart from beginning** — Always check document for existing content. User explicitly said "已经学习过的就不要在推送了".
2. **Evening > morning** — User preference is 20:00, not 08:00. Respect time preferences.
3. **Content must be progressive** — Each day should be measurably more advanced. Don't repeat concepts.
4. **Sync to document** — Content must be written to cloud doc, not just pushed. User wants a persistent record.
5. **Don't create duplicate cron jobs** — Check existing jobs before creating new ones. Remove old ones if replacing.
