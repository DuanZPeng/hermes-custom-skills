---
name: feishu
description: "Feishu (飞书/Lark) messaging platform rules: @mentions, group chat routing, rich text formatting."
tags: [feishu, lark, messaging, group-chat, at-mention]
---

# Feishu (飞书/Lark) Platform Rules

## @Mentions

Feishu requires XML-style tags to trigger real @mention notifications:

```
<at user_id="open_id">显示名称</at>
```

Plain text `@名字` does **NOT** trigger a notification — it's just text.

To find a user's `open_id`, check the `[Mentioned: ...]` annotation that appears in incoming messages.

## Group Chat Reply Routing

**Rule:** When @mentioned in a group chat window, reply **directly in that conversation**. Do NOT use `send_message` to send to a different target or chat.

- The conversation window IS the channel
- Other windows/chats cannot see messages from a different window
- `send_message` with explicit targets may route to the wrong conversation (e.g., a DM instead of the group)

## Markdown Formatting Rules

Feishu's post-type `md` elements **do NOT render markdown tables**. When content contains a markdown table (lines starting with `|`), the entire message is forced to plain text mode — all other markdown formatting (headers, bold, lists, code blocks) is also lost.

**Solution:** Never use markdown tables in Feishu messages. Convert tables to:
- **Lists** with bold labels: `**字段**: 值`
- **Headings** for categories
- **Code blocks** for structured data

## Pitfalls

- **Don't use `send_message` for group replies.** When the user is in a group chat and @mentions you, your regular response text goes to that group. Using `send_message` with a hardcoded `chat_id` often targets a DM or stale conversation, not the current group.
- **`send_message` list may not show group chats.** The available targets from `send_message(action='list')` may only show DMs, not active group conversations.
- **Markdown tables break formatting.** Any table in the content causes the entire message to be sent as plain text. Always use lists instead.
