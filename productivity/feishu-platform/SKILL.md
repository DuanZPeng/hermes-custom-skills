---
name: feishu-platform
description: "Feishu/Lark platform integration: messaging, document read/write, comment handling, markdown formatting rules."
version: 1.0.0
author: Hermes Agent
tags: [feishu, lark, messaging, documents, markdown, chinese]
platforms: [linux, macos, windows]
---

# Feishu/Lark Platform Integration

Feishu (飞书) is Lark's Chinese-market variant. Hermes integrates via the Feishu gateway for messaging and the lark_oapi SDK for document operations.

## ⚠️ CRITICAL: Markdown Table Limitation

**Feishu does NOT render Markdown tables in messages.** When content contains markdown tables (lines starting with `|`), the Feishu adapter forces **plain text mode**, which strips ALL markdown formatting (headers, bold, lists, code blocks).

**Impact:** A message with tables appears as unformatted plain text with no structure.

**Detection:** The adapter checks `_MARKDOWN_TABLE_RE = r"^\|.*\|\n\|[-|: ]+\|"` — any line starting with `|` followed by a separator line triggers text mode.

**Solution:** 
- **Never use markdown tables** in content sent to Feishu
- Convert table data to **list format** with bold labels
- Example conversion:

```markdown
# BAD (triggers plain text mode)
| 指数 | 收盘 | 涨跌幅 |
|------|------|--------|
| 上证 | 4135 | -1.02% |

# GOOD (renders properly)
**上证指数**
- 收盘：4135 | 涨跌幅：-1.02%

**深证成指**
- 收盘：15561 | 涨跌幅：-1.17%
```

**This applies to ALL Feishu messages:** cron job outputs, agent replies, send_message calls.

## Document Operations

完整读写脚本见 `references/feishu-doc-rw.py`。

### Reading Documents

`feishu_doc_read` tool **only works in Feishu doc comment context** (when replying to a document comment). It does NOT work in regular chat sessions.

**Workaround:** Use the lark_oapi SDK directly:

```python
import lark_oapi as lark
from lark_oapi.api.docx.v1 import RawContentDocumentRequest

app_secret = ''
with open('/root/.hermes/.env') as f:
    for line in f:
        if line.startswith('FEISHU_APP_SECRET='):
            app_secret = line.strip().split('=', 1)[1]
            break

client = lark.Client.builder() \
    .app_id('cli_a930f98889b81cb5') \
    .app_secret(app_secret) \
    .build()

request = RawContentDocumentRequest.builder() \
    .document_id('DOCUMENT_TOKEN') \
    .build()

response = client.docx.v1.document.raw_content(request)
if response.success():
    print(response.data.content)
```

### Writing to Documents

Append content blocks to a document:

```python
from lark_oapi.api.docx.v1 import (
    CreateDocumentBlockChildrenRequest,
    CreateDocumentBlockChildrenRequestBody
)

def make_text_block(text):
    return {
        "block_type": 2,
        "text": {
            "elements": [{"text_run": {"content": text}}],
            "style": {}
        }
    }

def make_heading_block(text, level=2):
    key = f"heading{level}"
    return {
        "block_type": 2 + level,
        key: {
            "elements": [{"text_run": {"content": text}}],
            "style": {}
        }
    }

def make_code_block(code):
    return {
        "block_type": 14,
        "code": {
            "elements": [{"text_run": {"content": code}}],
            "style": {"language": 49}  # 49=python
        }
    }

blocks = [make_heading_block("Title"), make_text_block("Content...")]

body = CreateDocumentBlockChildrenRequestBody.builder() \
    .children(blocks) \
    .build()

request = CreateDocumentBlockChildrenRequest.builder() \
    .document_id(doc_id) \
    .block_id(doc_id)  # document_id = root block_id \
    .document_revision_id(-1) \
    .request_body(body) \
    .build()

response = client.docx.v1.document_block_children.create(request)
```

### Block Types Reference

- `2` = Text paragraph
- `3` = Heading 1
- `4` = Heading 2
- `5` = Heading 3
- `14` = Code block (language: 49=python, 1=other)

## Comment Access Control

Config file: `~/.hermes/feishu_comment_rules.json`

```json
{
  "enabled": true,
  "policy": "allowlist",
  "allow_from": ["ou_USER_OPEN_ID"]
}
```

- Rules are **hot-reloaded** (no gateway restart needed)
- Default policy is "pairing" (requires pairing interaction)
- Use "allowlist" + user's open_id for direct access

## @ Mention Format

In Feishu, plain text `@名字` does NOT trigger notifications. Use XML format:

```xml
<at user_id="open_id">名字</at>
```

This requires rich-text post messages, not plain text.

## Messaging Targets

- **DM:** `feishu:oc_CHAT_ID (dm)`
- **Group:** `feishu:oc_CHAT_ID`
- **Thread:** `chat_id:thread_id`

To find group chat_id: ask user to @mention the bot in the group, then check gateway logs.

## Native Table Component (飞书卡片表格)

**Discovery (2026-05-16):** Feishu interactive (card) messages support a native `table` component that renders real tables!

### Conversion Function

The adapter now includes `_convert_md_table_to_feishu_card()` which automatically converts markdown tables to Feishu card format with native table component.

### Card Table JSON Structure

```json
{
  "tag": "table",
  "page_size": 10,
  "freeze_first_column": true,
  "columns": [
    {"name": "col_0", "display_name": "指数", "data_type": "text"},
    {"name": "col_1", "display_name": "收盘", "data_type": "number", "horizontal_align": "right"},
    {"name": "col_2", "display_name": "涨跌幅", "data_type": "text"}
  ],
  "rows": [
    {"col_0": "上证指数", "col_1": 4135.39, "col_2": "-1.02%"}
  ]
}
```

### Supported Data Types

| data_type | Description | Alignment |
|-----------|-------------|-----------|
| text | Plain text | Left |
| number | Numeric values | Right |
| lark_md | Markdown text | Left |
| options | Colored tags | Left |
| persons | User IDs | Left |
| date | Timestamps | Left |

### Implementation Details

- Location: `gateway/platforms/feishu.py`
- Functions: `_convert_md_table_to_feishu_card()`, `_parse_md_table_to_feishu_table()`
- Detection: `_MARKDOWN_TABLE_RE` regex triggers conversion
- Output: `msg_type: "interactive"` with card payload

### Example Full Card

```json
{
  "header": {
    "template": "blue",
    "title": {"content": "A股行情", "tag": "plain_text"}
  },
  "elements": [
    {"tag": "markdown", "content": "## 今日行情"},
    {"tag": "table", "columns": [...], "rows": [...]},
    {"tag": "markdown", "content": "以上是今日数据"}
  ]
}
```

## Supported Markdown Elements

Feishu supports these in post messages:
- Headers: `# ## ###`
- Bold: `**text**`
- Italic: `*text*`
- Strikethrough: `~~text~~`
- Code blocks: ` ``` `
- Inline code: `` `code` ``
- Lists: `- item` and `1. item`
- Links: `[text](url)`
- Blockquotes: `> text`

**NOT supported:** Tables, images (must use image_key upload), nested lists (limited).

## Cron Job Format Rules

When creating cron jobs that deliver to Feishu:
1. **Never include markdown tables** in the prompt template
2. Use list format with bold labels for structured data
3. Include explicit instruction: "不要使用Markdown表格（飞书不支持）"
4. Test with `cronjob(action='run')` before deploying
