---
name: feishu-integration
description: "Feishu (飞书/Lark) platform integration: messaging, document operations, comment handling, and workarounds for platform limitations."
triggers:
  - "feishu"
  - "飞书"
  - "lark"
  - "飞书文档"
  - "feishu doc"
  - "feishu comment"
  - "飞书评论"
tags: [feishu, lark, messaging, documents, china]
platforms: [linux, macos, windows]
---

# Feishu (飞书) Integration

Hermes integrates with Feishu via the Lark SDK for messaging and document operations.

## When to Use

- User asks about Feishu capabilities or limitations
- User wants to read/write Feishu documents
- User wants to interact with Feishu document comments
- User asks about Feishu bot setup or configuration
- User shares a Feishu document link

## Messaging

### Available Targets
Use `send_message(action='list')` to discover available Feishu targets:
- DM chats: `feishu:<chat_id> (dm)`
- Group chats: `feishu:<chat_id>` (requires correct chat_id)

### Message Format
- Feishu renders Markdown: bold, italic, code blocks, links
- Media files: include `MEDIA:/absolute/path` in message
- Long messages may be truncated by Feishu — keep concise

### @ Mention Format (Important!)
To @ mention a user in Feishu, use XML format in rich-text messages:
```xml
<at user_id="open_id">名字</at>
```
Plain text `@名字` does NOT trigger a real @ notification.

## Document Operations

### Tools Available

| Tool | Function | Context Required |
|------|----------|------------------|
| `feishu_doc_read` | Read document content | ⚠️ Comment context only |
| `feishu_drive_list_comments` | List document comments | Comment context only |
| `feishu_drive_list_comment_replies` | List comment replies | Comment context only |
| `feishu_drive_reply_comment` | Reply to a comment | Comment context only |
| `feishu_drive_add_comment` | Add whole-document comment | Comment context only |

### Critical Limitation: Document Read Context

**`feishu_doc_read` only works when invoked from a Feishu document comment event.**

When a user @ mentions Hermes in a Feishu document comment, the gateway:
1. Receives the comment event
2. Injects the Feishu lark client into the thread
3. The agent can then call `feishu_doc_read` to read the full document

When a user sends a Feishu doc link in chat (not from a comment), the tool returns:
```
"Feishu client not available (not in a Feishu comment context)"
```

### Workaround: Reading Documents from Chat

When a user shares a Feishu doc link in chat and wants you to read it:

1. **Ask the user to add a comment in the document** — they should @ Hermes in the comment
2. **The comment event triggers the gateway** — Hermes receives the event with the lark client
3. **Hermes can then read the full document** and reply in the comment

Alternative: Ask the user to copy-paste the document content directly.

### Document URL Parsing

Feishu document URLs follow this pattern:
```
https://<domain>/feishu.cn/docx/<doc_token>
https://<domain>/feishu.cn/wiki/<wiki_token>
```

Extract the token from the URL for use with `feishu_doc_read(doc_token=...)`.

## Comment Handling Flow

When someone @ mentions Hermes in a Feishu document comment:

1. Gateway receives `drive.notice.comment_add_v1` event
2. Adds OK reaction to acknowledge receipt
3. Fetches document metadata + comment details in parallel
4. Determines comment type:
   - **Whole-document comment**: Lists all whole comments for context
   - **Local (inline) comment**: Lists thread replies for context
5. Builds prompt with document content + comment context
6. Agent generates reply using feishu_doc + feishu_drive tools
7. Routes reply:
   - Whole → `add_whole_comment`
   - Local → `reply_to_comment` (falls back to `add_whole_comment` on error 1069302)

## Configuration

Feishu gateway requires in `config.yaml`:
```yaml
feishu:
  app_id: "cli_xxxxx"
  app_secret: "xxxxx"
  # Optional: verification_token, encrypt_key for event subscriptions
```

## Workaround: Reading Documents via SDK Directly

When `feishu_doc_read` fails with "not in a Feishu comment context", use the Lark SDK directly via terminal:

```python
#!/usr/bin/env python3
"""Read Feishu document content via Lark SDK (bypasses comment context requirement)."""
import lark_oapi as lark
from lark_oapi.api.docx.v1 import *
from pathlib import Path

# Read credentials from Hermes config
env_path = Path.home() / '.hermes' / '.env'
app_id, app_secret = '', ''
with open(env_path) as f:
    for line in f:
        if line.startswith('FEISHU_APP_ID='):
            app_id = line.strip().split('=', 1)[1]
        elif line.startswith('FEISHU_APP_SECRET='):
            app_secret = line.strip().split('=', 1)[1]

# Create client and read document
client = lark.Client.builder().app_id(app_id).app_secret(app_secret).build()
request = RawContentDocumentRequest.builder().document_id('<DOC_TOKEN>').build()
response = client.docx.v1.document.raw_content(request)

if response.success():
    print(response.data.content)
else:
    print(f'Failed: code={response.code}, msg={response.msg}')
```

Run via: `/usr/local/lib/hermes-agent/venv/bin/python3 /path/to/script.py`

**Important**: Extract `<DOC_TOKEN>` from the Feishu URL:
- `https://xxx.feishu.cn/docx/SAa5dqymcoztevxLfCrcqQ3unyf` → token is `SAa5dqymcoztevxLfCrcqQ3unyf`

## Comment Access Rules

Configure allowed users in `~/.hermes/feishu_comment_rules.json`:
```json
{
  "enabled": true,
  "policy": "allowlist",
  "allow_from": ["ou_user_open_id_1", "ou_user_open_id_2"]
}
```

Rules are hot-reloaded (no restart needed). Default policy is "pairing" which requires explicit pairing.

## Pitfalls

1. **Cannot read docs via built-in tool from chat context** — `feishu_doc_read` requires being in a comment event handler. Use the SDK workaround above instead.
2. **No document creation/editing via built-in tools** — Hermes cannot create or edit Feishu documents through the gateway tools. Only comment operations are supported natively.
3. **Group chat chat_id unknown** — `send_message(action='list')` may only show DM targets. Ask user for group chat_id (format: `oc_xxxxxxx`) or have them @ Hermes in the group.
4. **@ mention format** — Must use `<at user_id="open_id">名字</at>` XML format, not plain text `@名字`.
5. **Long messages truncated** — Feishu has message length limits. Split long content into multiple messages or use documents.
6. **API rate limits** — Feishu has rate limits on API calls. Avoid rapid consecutive requests.
