"""写入内容到飞书文档 - 使用 lark_oapi SDK"""
import lark_oapi as lark
from lark_oapi.api.docx.v1 import (
    RawContentDocumentRequest,
    CreateDocumentBlockChildrenRequest,
    CreateDocumentBlockChildrenRequestBody
)
import json

# 读取 app_secret
app_secret = ''
with open('/root/.hermes/.env') as f:
    for line in f:
        if line.startswith('FEISHU_APP_SECRET='):
            app_secret = line.strip().split('=', 1)[1]
            break

# 创建client
client = lark.Client.builder() \
    .app_id('cli_a930f98889b81cb5') \
    .app_secret(app_secret) \
    .build()

doc_id = 'SAa5dqymcoztevxLfCrcqQ3unyf'

def make_text_block(text):
    """创建文本段落block"""
    return {
        "block_type": 2,
        "text": {
            "elements": [{"text_run": {"content": text}}],
            "style": {}
        }
    }

def make_heading_block(text, level=2):
    """创建标题block (level: 1-9)"""
    key = f"heading{level}"
    return {
        "block_type": 2 + level,
        key: {
            "elements": [{"text_run": {"content": text}}],
            "style": {}
        }
    }

def make_code_block(code, language=49):
    """创建代码块 (language: 49=python, 1=其他)"""
    return {
        "block_type": 14,
        "code": {
            "elements": [{"text_run": {"content": code}}],
            "style": {"language": language}
        }
    }

def read_document(doc_id):
    """读取文档内容"""
    request = RawContentDocumentRequest.builder() \
        .document_id(doc_id) \
        .build()
    response = client.docx.v1.document.raw_content(request)
    if response.success():
        return response.data.content
    else:
        raise Exception(f"读取失败: {response.code} {response.msg}")

def append_blocks(doc_id, blocks):
    """追加内容块到文档末尾"""
    body = CreateDocumentBlockChildrenRequestBody.builder() \
        .children(blocks) \
        .build()
    request = CreateDocumentBlockChildrenRequest.builder() \
        .document_id(doc_id) \
        .block_id(doc_id) \
        .document_revision_id(-1) \
        .request_body(body) \
        .build()
    response = client.docx.v1.document_block_children.create(request)
    if response.success():
        return True
    else:
        raise Exception(f"写入失败: {response.code} {response.msg}")

# 示例：追加内容
if __name__ == '__main__':
    blocks = [
        make_heading_block("新内容标题", 2),
        make_text_block("这是一段正文内容。"),
        make_code_block('print("Hello World")'),
    ]
    result = append_blocks(doc_id, blocks)
    print(f"写入{'成功' if result else '失败'}")
