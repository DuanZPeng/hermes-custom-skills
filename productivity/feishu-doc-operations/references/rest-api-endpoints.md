# Feishu REST API Endpoints

## Authentication

### Get Tenant Access Token
```
POST https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal
Body: {"app_id": "xxx", "app_secret": "xxx"}
Response: {"tenant_access_token": "xxx", "code": 0}
```

## Document Operations

### Get Document
```
GET https://open.feishu.cn/open-apis/docx/v1/documents/{document_id}
Authorization: Bearer {tenant_access_token}
```

### Get Document Raw Content (Plain Text)
```
GET https://open.feishu.cn/open-apis/docx/v1/documents/{document_id}/raw_content
Authorization: Bearer {tenant_access_token}
Response: {"data": {"content": "..."}, "code": 0}
```

### List Document Blocks
```
GET https://open.feishu.cn/open-apis/docx/v1/documents/{document_id}/blocks
Authorization: Bearer {tenant_access_token}
Params: page_size=500, page_token=xxx
```

### Create Block Children (Insert Content)
```
POST https://open.feishu.cn/open-apis/docx/v1/documents/{document_id}/blocks/{block_id}/children
Authorization: Bearer {tenant_access_token}
Content-Type: application/json

Body:
{
  "children": [
    {
      "block_type": 2,
      "text": {
        "elements": [{"text_run": {"content": "Hello"}}]
      }
    }
  ],
  "index": -1  // -1 = append at end
}
```

## Block Types

| Type ID | Name | Description |
|---------|------|-------------|
| 1 | Page | Document root |
| 2 | Text | Paragraph text |
| 3 | Heading 1 | H1 |
| 4 | Heading 2 | H2 |
| 5 | Heading 3 | H3 |
| 6 | Heading 4 | H4 |
| 7 | Heading 5 | H5 |
| 8 | Heading 6 | H6 |
| 9 | Heading 7 | H7 |
| 10 | Heading 8 | H8 |
| 11 | Heading 9 | H9 |
| 12 | Bullet | Bullet list |
| 13 | Ordered | Ordered list |
| 14 | Code | Code block |
| 15 | Quote | Block quote |
| 22 | Divider | Horizontal rule |

## Text Element Styles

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
      "language": 49  // Code block language
    }
  }
}
```

### Language Codes

| Code | Language |
|------|----------|
| 1 | PlainText |
| 2 | ABAP |
| 3 | Ada |
| 4 | Apache |
| 5 | Apex |
| 6 | Assembly |
| 7 | Bash |
| 8 | CSharp |
| 9 | C++ |
| 10 | C |
| 11 | COBOL |
| 12 | CSS |
| 13 | CoffeeScript |
| 14 | D |
| 15 | Dart |
| 16 | Delphi |
| 17 | Django |
| 18 | Dockerfile |
| 19 | Erlang |
| 20 | Fortran |
| 21 | FoxPro |
| 22 | Go |
| 23 | Groovy |
| 24 | HTML |
| 25 | HTMLBars |
| 26 | HTTP |
| 27 | Haskell |
| 28 | JSON |
| 29 | Java |
| 30 | JavaScript |
| 31 | Julia |
| 32 | Kotlin |
| 33 | LateX |
| 34 | Lisp |
| 35 | Logo |
| 36 | Lua |
| 37 | MATLAB |
| 38 | Makefile |
| 39 | Markdown |
| 40 | Nginx |
| 41 | Objective-C |
| 42 | OpenEdgeABL |
| 43 | PHP |
| 44 | Perl |
| 45 | PostScript |
| 46 | Power Shell |
| 47 | Prolog |
| 48 | ProtoBuf |
| 49 | Python |
| 50 | R |
| 51 | RPG |
| 52 | Ruby |
| 53 | Rust |
| 54 | SAS |
| 55 | SCSS |
| 56 | SQL |
| 57 | Scala |
| 58 | Scheme |
| 59 | Scratch |
| 60 | Shell |
| 61 | Swift |
| 62 | Thrift |
| 63 | TypeScript |
| 64 | VBScript |
| 65 | Visual Basic |
| 66 | XML |
| 67 | YAML |
| 68 | CMake |
| 69 | Diff |
| 70 | Gherkin |
| 71 | GraphQL |
| 72 | OpenGL Shading Language |
| 73 | Properties |
| 74 | Solidity |
| 75 | TOML |
