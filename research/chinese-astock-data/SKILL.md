---
name: chinese-astock-data
description: "A股数据获取：指数行情、个股行情、搜索、K线、板块、热门股票、财经新闻。基于AKShare + 新浪财经API。"
version: 1.0.0
author: Hermes Agent
tags: [astock, finance, china, stock, akshare, quantitative, trading]
platforms: [linux, macos, windows]
---

# A股数据获取工具

## 环境配置

**Python虚拟环境:** `/root/.hermes/astock-env/`
**查询脚本:** `/root/.hermes/scripts/astock.py`

激活环境并运行：
```bash
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py <command>
```

## 命令列表

完整脚本见 `scripts/astock.py`。

| 命令 | 说明 | 示例 |
|------|------|------|
| `index` | 主要指数行情（上证/深证/创业板/沪深300/中证500/科创50） | `astock.py index` |
| `quote <code>` | 个股实时行情 | `astock.py quote 600519` |
| `search <keyword>` | 搜索股票（支持中文名称） | `astock.py search 茅台` |
| `hot` | 热门股票涨跌幅排序（TOP 20） | `astock.py hot` |
| `board` | 行业板块行情 | `astock.py board` |
| `news` | 财经要闻 | `astock.py news` |
| `kline <code> [days]` | K线历史数据（默认30天） | `astock.py kline 600519 60` |

## 数据源

| 数据源 | 用途 | 特点 |
|--------|------|------|
| **新浪财经API** | 个股实时行情、热门股票 | 稳定，支持批量查询 |
| **东方财富API** | 指数行情、新闻 | 速度快，部分接口不稳定 |
| **AKShare** | 板块行情、K线历史、个股详情 | 功能全面，需安装 |

## 常见股票代码

| 股票 | 代码 | 板块 |
|------|------|------|
| 贵州茅台 | 600519 | 沪A |
| 宁德时代 | 300750 | 创业板 |
| 比亚迪 | 002594 | 深A |
| 中国平安 | 601318 | 沪A |
| 招商银行 | 600036 | 沪A |

**代码前缀规则：**
- `6` 开头 → 沪A (sh)
- `0`、`3` 开头 → 深A (sz)
- `4`、`8` 开头 → 北交所 (bj)

## API接口详情

### 新浪财经实时行情

```
GET https://hq.sinajs.cn/list=sh600519,sz000858
```

返回格式：`var hq_str_sh600519="名称,昨收,今开,最新价,最高,最低,...,日期,时间,00,";`

字段顺序：
- 0: 名称
- 1: 今开
- 2: 昨收
- 3: 最新价
- 4: 最高
- 5: 最低
- 8: 成交量（股）
- 9: 成交额（元）
- 30: 日期
- 31: 时间

### 东方财富指数行情

```
GET https://push2.eastmoney.com/api/qt/ulist.np/get
Params: fltt=2, secids=1.000001,0.399001,0.399006,1.000300,1.000905,1.000688
        fields=f2,f3,f4,f5,f6,f7,f8,f12,f14
```

**注意：** 东方财富部分接口可能返回502错误，使用新浪财经作为备用。

### 东方财富股票搜索

```
GET https://searchapi.eastmoney.com/api/suggest/get
Params: input=茅台, type=14, count=10
```

## Pitfalls

1. **东方财富API不稳定** — 部分接口返回502，脚本已内置新浪财经备用方案
2. **AKShare批量查询慢** — `stock_zh_a_spot_em()`获取全部A股需58页，易超时；改用单只查询
3. **非交易时间** — 实时行情返回上一交易日数据
4. **代理配置** — 如需代理，在requests调用中添加proxies参数

## 安装AKShare

```bash
apt-get install -y python3.11-venv
python3 -m venv /root/.hermes/astock-env
/root/.hermes/astock-env/bin/pip install akshare
```

## 验证安装

```bash
/root/.hermes/astock-env/bin/python3 /root/.hermes/scripts/astock.py index
```
