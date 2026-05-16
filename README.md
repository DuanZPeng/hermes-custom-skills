# 🛠️ Hermes Agent 自定义技能库

Hermes Agent 自定义技能集合 — 飞书集成、A股数据、量化学习推送、天气播报等。

## 📁 技能目录

### 📊 research/ — 数据与研究

| 技能 | 用途 | 使用方法 |
|------|------|----------|
| **a-share-stock-research** | A股股票研究：行情查询、技术分析、新闻情绪 | `skill_view(name='a-share-stock-research')` |
| **chinese-astock-data** | A股数据获取：指数行情、个股行情、K线、板块、热门股票 | `skill_view(name='chinese-astock-data')` |
| **quantitative-learning-push** | 量化金融学习定时推送：60天课程计划，自动写入飞书文档 | `skill_view(name='quantitative-learning-push')` |

### 💼 productivity/ — 生产力工具

| 技能 | 用途 | 使用方法 |
|------|------|----------|
| **feishu** | 飞书平台规则：@提及、消息格式、XML格式 | `skill_view(name='feishu')` |
| **feishu-doc-operations** | 飞书文档操作：读取、写入、评论、REST API | `skill_view(name='feishu-doc-operations')` |
| **feishu-integration** | 飞书集成：消息、文档、自动化工作流 | `skill_view(name='feishu-integration')` |
| **feishu-platform** | 飞书平台：消息格式、卡片组件、API端点 | `skill_view(name='feishu-platform')` |
| **scheduled-learning-push** | 定时学习推送：每日晚间推送学习内容到飞书 | `skill_view(name='scheduled-learning-push')` |
| **weather-forecast-cron** | 天气播报定时任务：每日早晚自动推送天气预报 | `skill_view(name='weather-forecast-cron')` |

## 🚀 安装方式

将技能目录复制到 `~/.hermes/skills/` 对应分类下即可：

```bash
# 示例：安装飞书相关技能
cp -r productivity/feishu ~/.hermes/skills/productivity/
cp -r productivity/feishu-platform ~/.hermes/skills/productivity/

# 示例：安装A股研究技能
cp -r research/a-share-stock-research ~/.hermes/skills/research/
cp -r research/chinese-astock-data ~/.hermes/skills/research/
```

Hermes Agent 会自动发现新技能，无需重启。

## ⚙️ 前置依赖

- **A股数据技能**：需要安装 `pip install akshare`，配置脚本路径
- **飞书技能**：需要配置飞书 App ID/Secret（参考各技能的 SKILL.md）
- **天气播报**：需要配置和风天气 API Key

## 📖 技能说明

每个技能目录下都有 `SKILL.md` 文件，包含完整的使用说明、API 端点、配置要求和示例。在 Hermes Agent 中使用 `skill_view(name='技能名')` 即可查看。

---

*由 [Hermes Agent](https://github.com/nousresearch/hermes-agent) 自动生成和维护*
