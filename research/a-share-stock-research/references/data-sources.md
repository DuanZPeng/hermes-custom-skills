# A-Share Data Sources Comparison

## AKShare vs Tushare vs East Money

| Feature | AKShare | Tushare | East Money (Web) |
|---------|---------|---------|------------------|
| **Cost** | Free | Free tier + Pro | Free (scraping) |
| **API Key** | No | Yes (tushare.pro) | No |
| **Real-time** | Yes (during hours) | No (delayed) | Yes |
| **Historical** | Full | Full | Limited |
| **Financials** | Basic | Detailed | Basic |
| **Rate Limit** | None (reasonable) | 200/min (free) | Anti-bot |
| **Stability** | High | High | Medium (HTML changes) |
| **Install** | `pip install akshare` | `pip install tushare` | Browser/curl |

## AKShare Quick Reference

### Market Overview
```python
import akshare as ak

# 沪深京A股实时行情
spot = ak.stock_zh_a_spot_em()
# Columns: 代码, 名称, 最新价, 涨跌幅, 涨跌额, 成交量, 成交额, 振幅, 最高, 最低, 今开, 昨收, 量比, 换手率, 市盈率, 市净率

# 上证指数
sh_index = ak.stock_zh_index_daily(symbol="sh000001")

# 深证成指
sz_index = ak.stock_zh_index_daily(symbol="sz399001")
```

### Individual Stock
```python
# 日K线 (前复权)
hist = ak.stock_zh_a_hist(
    symbol="600519",      # 股票代码
    period="daily",        # daily/weekly/monthly
    start_date="20240101",
    end_date="20241231",
    adjust="qfq"           # qfq前复权, hfq后复权, ""不复权
)

# 分时数据
minute = ak.stock_zh_a_hist_min_em(symbol="600519", period="1")

# 资金流向
flow = ak.stock_individual_fund_flow(stock="600519", market="sh")
```

### Sector Analysis
```python
# 行业板块列表
industries = ak.stock_board_industry_name_em()

# 某行业成分股
members = ak.stock_board_industry_cons_em(symbol="白酒")

# 概念板块列表
concepts = ak.stock_board_concept_name_em()

# 某概念成分股
members = ak.stock_board_concept_cons_em(symbol="人工智能")
```

### Financial Data
```python
# 主要财务指标
indicator = ak.stock_financial_analysis_indicator(symbol="600519")

# 资产负债表
balance = ak.stock_balance_sheet_by_report_em(symbol="600519")

# 利润表
income = ak.stock_profit_sheet_by_report_em(symbol="600519")

# 现金流量表
cashflow = ak.stock_cash_flow_sheet_by_report_em(symbol="600519")
```

## Tushare Quick Reference

### Setup
```python
import tushare as ts
ts.set_token('YOUR_TOKEN_HERE')  # Get from tushare.pro
pro = ts.pro_api()
```

### Common Queries
```python
# 股票列表
stocks = pro.stock_basic(exchange='', list_status='L',
                          fields='ts_code,name,industry,market,list_date')

# 日线行情
daily = pro.daily(ts_code='600519.SH', start_date='20240101')

# 复权因子
adj = pro.adj_factor(ts_code='600519.SH')

# 财务指标
fina = pro.fina_indicator(ts_code='600519.SH')

# 利润表
income = pro.income(ts_code='600519.SH')

# 资产负债表
balance = pro.balancesheet(ts_code='600519.SH')
```

## Useful Web Sources (No API)

| Source | URL | Data |
|--------|-----|------|
| 东方财富 | quote.eastmoney.com | 实时行情 |
| 同花顺 | www.10jqka.com.cn | 资讯、研报 |
| 雪球 | xueqiu.com | 社区讨论、估值 |
| 巨潮资讯 | cninfo.com.cn | 公告、财报 |
| 中国结算 | chinaclear.cn | 筹码分布 |
