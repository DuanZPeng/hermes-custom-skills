"""飞书文档读写工具 - 用于量化学习内容同步"""
import lark_oapi as lark
from lark_oapi.api.docx.v1 import (
    RawContentDocumentRequest,
    CreateDocumentBlockChildrenRequest,
    CreateDocumentBlockChildrenRequestBody
)

def get_client():
    """创建飞书API客户端"""
    app_secret = ''
    with open('/root/.hermes/.env') as f:
        for line in f:
            if line.startswith('FEISHU_APP_SECRET='):
                app_secret = line.strip().split('=', 1)[1]
                break
    
    return lark.Client.builder() \
        .app_id('cli_a930f98889b81cb5') \
        .app_secret(app_secret) \
        .build()

def read_document(client, doc_id):
    """读取文档全文"""
    request = RawContentDocumentRequest.builder() \
        .document_id(doc_id) \
        .build()
    response = client.docx.v1.document.raw_content(request)
    if response.success():
        return response.data.content
    else:
        raise Exception(f"读取失败: {response.code} {response.msg}")

def make_text_block(text):
    return {
        "block_type": 2,
        "text": {"elements": [{"text_run": {"content": text}}], "style": {}}
    }

def make_heading_block(text, level=2):
    return {
        "block_type": 2 + level,
        f"heading{level}": {"elements": [{"text_run": {"content": text}}], "style": {}}
    }

def make_code_block(code, language=49):
    return {
        "block_type": 14,
        "code": {"elements": [{"text_run": {"content": code}}], "style": {"language": language}}
    }

def append_blocks(client, doc_id, blocks):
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

if __name__ == '__main__':
    doc_id = 'SAa5dqymcoztevxLfCrcqQ3unyf'
    client = get_client()
    
    # 读取文档
    content = read_document(client, doc_id)
    print(f"文档长度: {len(content)} 字符")
    
    # 示例：追加内容
    # blocks = [make_heading_block("测试标题"), make_text_block("测试内容")]
    # append_blocks(client, doc_id, blocks)
