# Active A-Share Cron Jobs (as of 2026-05-15)

## A股午间行情分析
- **Job ID**: `797484282c0b`
- **Schedule**: `30 11 * * 1-5` (Mon-Fri 11:30)
- **Commands**: `astock.py index`, `astock.py board`, `astock.py news`
- **Output**: 指数表格 + 板块涨跌 + 财经要闻

## A股收盘行情分析
- **Job ID**: `f158ec8d6903`
- **Schedule**: `0 16 * * 1-5` (Mon-Fri 16:00)
- **Commands**: `astock.py index`, `astock.py hot`, `astock.py board`, `astock.py news`
- **Output**: 完整分析 — 指数 + 热门个股 + 板块 + 新闻 + 技术面 + 展望

## Delivery
Both deliver to Feishu: `oc_aeeac4542ac45a5d2e5710edee29513c (dm)`, thread `om_x100b6f6c514f1464b3df1dc09c50c78`
