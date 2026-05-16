---
name: feishu-doc-operations
description: "Feishu/Lark document operations — read, write, comment via API. Covers SDK limitations and REST API workarounds."
version: 1.0.0
author: Hermes Agent
tags: [feishu, lark, document, api, productivity]
platforms: [linux, macos, windows]
---

# Feishu Document Operations

Read, write, and manage Feishu/Lark documents via the Open API.

## When to Use

- User asks to read a Feishu document
- User asks to write/create content in a Feishu document
- User asks to manage document comments
- User shares a Feishu document link (`https://*.feishu.cn/docx/...`)

## Prerequisites

- Feishu app credentials in `~/.hermes/.env`:
  - `FEISHU_APP_ID`
  - `FEISHU_APP_SECRET`
- Python package: `lark_oapi` (usually pre-installed with Hermes)

## Reading Documents

### Method 1: Built-in Tool (Comment Context Only)

`feishu_doc_read` only works when invoked from a **Feishu document comment reply** event. It cannot be used in regular chat sessions.

### Method 2: SDK API (Any Context) ✅ RECOMMENDED

```python
import lark_oapi as lark
from lark_oapi.api.docx.v1 import *
from pathlib import Path

# Load credentials
env_path = Path.home() / '.hermes' / '.env'
app_id, app_secret = '', ''
with open(env_path) as f:
    for line in f:
        if line.startswith('FEISHU_APP_ID='):
            app_id = line.strip().split('=', 1)[1]
        elif line.startswith('FEISHU_APP_SECRET='):
            app_secret = line.strip().split('=', 1)[1]

client = lark.Client.builder().app_id(app_id).app_secret(app_secret).build()

# Read document content
request = RawContentDocumentRequest.builder().document_id('<DOC_TOKEN>').build()
response = client.docx.v1.document.raw_content(request)

if response.success():
    content = response.data.content  # Plain text content
```

**Extract DOC_TOKEN from URL:** `https://*.feishu.cn/docx/SAa5dqymcoztevxLfCrcqQ3unyf` → token is `SAa5dqymcoztevxLfCrcqQ3unyf`

### Method 3: Get Document Metadata

```python
request = GetDocumentRequest.builder().document_id('<DOC_TOKEN>').build()
response = client.docx.v1.document.get(request)
if response.success():
    doc = response.data.document
    print(f"Revision: {doc.revision_id}")
```

## Writing Documents

### ⚠️ Critical: SDK Insert Fails, REST API Works

The SDK's `document_block_children.create()` method returns `"invalid operation"` for block insertion. **Use the REST API directly instead.**

### REST API for Block Insertion ✅

```python
import requests
import json

# Get tenant access token
token_url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
token_resp = requests.post(token_url, json={"app_id": APP_ID, "app_secret": APP_SECRET})
tenant_token = token_resp.json().get("tenant_access_token")

# Insert blocks
doc_id = '<DOC_TOKEN>'
url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children"
headers = {"Authorization": f"Bearer {tenant_token}", "Content-Type": "application/json"}

payload = {
    "children": [
        # Heading 2
        {"block_type": 4, "heading2": {"elements": [{"text_run": {"content": "Title"}}]}},
        # Heading 3
        {"block_type": 5, "heading3": {"elements": [{"text_run": {"content": "Subtitle"}}]}},
        # Text
        {"block_type": 2, "text": {"elements": [{"text_run": {"content": "Body text"}}]}},
        # Bold text
        {"block_type": 2, "text": {"elements": [{"text_run": {"content": "Bold", "text_element_style": {"bold": True}}}]}},
        # Italic text
        {"block_type": 2, "text": {"elements": [{"text_run": {"content": "Italic", "text_element_style": {"italic": True}}}]}},
        # Code block
        {"block_type": 14, "code": {"elements": [{"text_run": {"content": "print('hello')"}}]}},
    ],
    "index": -1  # -1 = append at end
}

resp = requests.post(url, headers=headers, json=payload)
result = resp.json()
# result['code'] == 0 means success
```

### Block Type Reference

| Type | ID | Description |
|------|-----|-------------|
| Page | 1 | Document root |
| Text | 2 | Paragraph text |
| Heading 1 | 3 | H1 |
| Heading 2 | 4 | H2 |
| Heading 3 | 5 | H3 |
| Code | 14 | Code block |

### Text Element Styles

```json
{
  "text_run": {
    "content": "text",
    "text_element_style": {
      "bold": true,
      "italic": true,
      "strikethrough": true,
      "underline": true,
      "inline_code": true,
      "language": 49  // 49 = Python for code blocks
    }
  }
}
```

### Language Codes for Code Blocks

| Code | Language |
|------|----------|
| 1 | PlainText |
| 2 | ABAP |
| 29 | Go |
| 37 | Java |
| 40 | JavaScript |
| 42 | Lua |
| 44 | MySQL |
| 49 | Python |
| 52 | Shell |
| 54 | TypeScript |

### Block Type Reference

### List Comments

```python
# Via built-in tool (works in comment context)
feishu_drive_list_comments(file_token="<DOC_TOKEN>")

# Via SDK
from lark_oapi.api.drive.v1 import *
request = ListFileCommentRequest.builder() \
    .file_token("<DOC_TOKEN>") \
    .file_type("docx") \
    .page_size(100) \
    .build()
response = client.drive.v1.file_comment.list(request)
```

### Add Comment

```python
feishu_drive_add_comment(file_token="<DOC_TOKEN>", content="Comment text")
```

### Reply to Comment

```python
feishu_drive_reply_comment(file_token="<DOC_TOKEN>", comment_id="<ID>", content="Reply")
```

## Comment Access Rules

Configure in `~/.hermes/feishu_comment_rules.json`:

```json
{
  "enabled": true,
  "policy": "allowlist",
  "allow_from": ["ou_xxxxxxxx"]  // User open_id
}
```

Rules are hot-reloaded (no restart needed).

## Pitfalls

1. **SDK block insertion fails**: Use REST API directly (see Writing Documents section)
2. **feishu_doc_read only works in comment context**: Use SDK `raw_content` API for any-context reading
3. **Markdown tables in messages**: Feishu doesn't render markdown tables in post messages. When content has tables, the entire message is forced to plain text. Convert tables to lists.
4. **Document pagination**: Documents with 500+ blocks require paginated fetching using `page_token`
5. **Revision ID**: Use `-1` for latest revision when inserting blocks

## References

- See `references/rest-api-endpoints.md` for complete REST API endpoint reference with language codes
- See `references/block-types.md` for complete block type reference
