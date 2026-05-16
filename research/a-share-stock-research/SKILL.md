---
name: a-share-stock-research
description: "Research A-share (中国A股) stocks: data sources, analysis tools, and market data retrieval for Shanghai/Shenzhen markets."
version: 1.0.0
author: Hermes Agent
tags: [stock, a-share, china, finance, akshare, tushare, investment]
platforms: [linux, macos, windows]
---

# A-Share Stock Research (中国A股研究)

Research tools and data sources for Chinese A-share markets (Shanghai, Shenzhen, Beijing).

## When to Use

- User asks about A-share stocks, Chinese stock market, or mainland China equities
- User wants stock quotes, historical data, financial statements for Chinese companies
- User asks about sectors, indices (上证指数, 深证成指, 创业板指, 科创50)
- User wants fundamental or technical analysis of Chinese stocks

## Built-in Skills Assessment

Hermes Agent's **Finance category** (8 skills) is primarily US-focused:

| Skill | Coverage | A-Share Support |
|-------|----------|-----------------|
| stocks | Yahoo Finance | Limited — delayed quotes, no real-time |
| dcf-model | Excel valuation | Generic — works with any data |
| comps-analysis | Excel comparables | Generic — works with any data |
| 3-statement-model | Excel financials | Generic — works with any data |

**Verdict**: The `stocks` skill (Yahoo Finance) has limited A-share coverage. For serious A-share research, use dedicated Chinese data libraries.

## Recommended Data Sources

### 1. AKShare (推荐)
```bash
pip install akshare
```

Python library for Chinese financial data. Free, no API key required.

```python
import akshare as ak

# 实时行情
df = ak.stock_zh_a_spot_em()  # 所有A股实时行情

# 个股历史K线
df = ak.stock_zh_a_hist(symbol="000001", period="daily", start_date="20240101")

# 财务数据
df = ak.stock_financial_abstract_ths(symbol="000001")

# 板块行情
df = ak.stock_board_industry_name_em()  # 行业板块
df = ak.stock_board_concept_name_em()   # 概念板块
```

### 2. Tushare
```bash
pip install tushare
```

Requires registration at tushare.pro for API token. More structured data.

```python
import tushare as ts
ts.set_token('YOUR_TOKEN')
pro = ts.pro_api()

# 股票列表
df = pro.stock_basic(exchange='', list_status='L')

# 日线行情
df = pro.daily(ts_code='000001.SZ', start_date='20240101')

# 财务指标
df = pro.fina_indicator(ts_code='000001.SZ')
```

### 3. East Money (东方财富) Web Scraping
For real-time data without API:
- `quote.eastmoney.com` — 实时行情
- `data.eastmoney.com` — 资金流向、龙虎榜
- `emweb.securities.eastmoney.com` — 财务数据

## Common A-Share Queries

| Query | AKShare Function |
|-------|------------------|
| 实时行情 | `stock_zh_a_spot_em()` |
| 历史K线 | `stock_zh_a_hist(symbol, period)` |
| 财务报表 | `stock_financial_abstract_ths(symbol)` |
| 行业板块 | `stock_board_industry_name_em()` |
| 概念板块 | `stock_board_concept_name_em()` |
| 资金流向 | `stock_individual_fund_flow(stock)` |
| 龙虎榜 | `stock_lhb_detail_em()` |
| 融资融券 | `stock_margin_detail_szse()` |

## Stock Code Formats

| Exchange | Format | Example |
|----------|--------|---------|
| 上交所 (SSE) | 6xxxxx | 600519 (贵州茅台) |
| 深交所 (SZSE) | 0xxxxx / 3xxxxx | 000001 (平安银行), 300750 (宁德时代) |
| 北交所 (BSE) | 8xxxxx | 830799 |

**Note**: Tushare uses suffix format: `000001.SZ`, `600519.SH`

## Configured Environment (2026-05-15)

**Pre-installed and tested:**
- Python venv: `/root/.hermes/astock-env/`
- AKShare v1.18.60
- Query script: `/root/.hermes/scripts/astock.py`

```bash
# Quick use
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py index       # 主要指数
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py quote 600519 # 个股行情
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py search 茅台  # 搜索
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py hot         # 热门股票
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py kline 600519 # K线
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py board       # 板块
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py news        # 财经新闻
```

## API Reliability (Tested 2026-05-15)

| Data Source | Reliability | Notes |
|-------------|-------------|-------|
| **Sina Finance** `hq.sinajs.cn` | ⭐⭐⭐ Best | Individual stock quotes. Requires `Referer: https://finance.sina.com.cn/` |
| **EastMoney** `push2.eastmoney.com/api/qt/ulist.np` | ⭐⭐⭐ Good | Index data |
| **EastMoney** `push2.eastmoney.com/api/qt/stock/get` | ⭐ Occasional 502 | Use Sina instead |
| **AKShare** `stock_zh_a_spot_em()` | ⭐ Unreliable | 58 pages, connection drops |
| **AKShare** `stock_individual_info_em()` | ⭐⭐⭐ Good | Stock metadata |
| **AKShare** `stock_zh_a_hist()` | ⭐⭐⭐ Good | K-line history |
| **AKShare** `stock_board_industry_name_em()` | ⭐⭐⭐ Good | Industry boards |

**Key learning**: For real-time individual stock quotes, Sina Finance API is more reliable than EastMoney's push2 API or AKShare's bulk download.

## Pitfalls

- Yahoo Finance (`stocks` skill) has delayed and incomplete A-share data — don't rely on it for Chinese market research
- AKShare functions change names between versions — check `ak.stock_zh_a_hist()` vs older `ak.stock_zh_a_daily()`
- Some AKShare functions require market hours (9:30-15:00 CST) for real-time data
- Tushare free tier has rate limits (200 calls/min) and data access restrictions
- A-share stock codes: leading zeros matter! `000001` not `1`

## Scheduled Market Analysis (Cron Jobs)

For daily A-share market reports, create cron jobs with `cronjob(action='create')`:

### Two-Job Pattern (Midday + Close)
- **Midday (11:30)**: Quick snapshot after morning session — indices, sectors, news
- **Close (16:00)**: Full analysis after market close — indices, hot stocks, sectors, outlook

### Cron Expressions
```
30 11 * * 1-5    # Weekdays 11:30 AM (午间)
0 16 * * 1-5     # Weekdays 4:00 PM (收盘)
```

### Prompt Template
```
执行以下命令获取A股数据，然后分析并播报：
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py index
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py hot
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py board
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py news

用中文播报，包含：三大指数表格、成交量、板块涨跌、热门个股、财经要闻。
收盘版额外包含：技术面分析、次日展望、免责声明。
```

### Toolsets Required
- `terminal` — to run astock.py scripts
- `web` — for supplementary research

## See Also

- `references/data-sources.md` — Detailed API comparisons and examples
- `scripts/astock.py` — Pre-built query script (index, quote, search, kline, hot, board, news)
