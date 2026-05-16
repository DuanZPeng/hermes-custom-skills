#!/usr/bin/env python3
"""
A股数据查询工具 - 基于 AKShare + 新浪财经 + 东方财富 API
用法:
  python3 astock.py index          # 主要指数行情
  python3 astock.py quote 600519   # 个股行情
  python3 astock.py search 茅台    # 搜索股票
  python3 astock.py kline 600519   # K线数据（近30日）
  python3 astock.py news           # 财经要闻
  python3 astock.py hot            # 热门股票
  python3 astock.py board          # 板块行情
"""

import sys
import json
import requests
from datetime import datetime

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://quote.eastmoney.com/',
}

def get_index():
    """获取主要指数行情（东方财富API）"""
    url = 'https://push2.eastmoney.com/api/qt/ulist.np/get'
    params = {
        'fltt': 2,
        'secids': '1.000001,0.399001,0.399006,1.000300,1.000905,1.000688',
        'fields': 'f2,f3,f4,f5,f6,f7,f8,f12,f14',
    }
    r = requests.get(url, params=params, headers=HEADERS, timeout=15)
    data = r.json()

    print("📊 A股主要指数行情")
    print(f"更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    for item in data['data']['diff']:
        name = item['f14']
        price = item['f2']
        change_pct = item['f3']
        change = item['f4']
        arrow = "🔴" if change_pct < 0 else "🟢" if change_pct > 0 else "⚪"
        sign = "+" if change_pct > 0 else ""
        print(f"{arrow} {name:<8} {price:>10.2f} {sign}{change_pct:>6.2f}% {sign}{change:>8.2f}")

def get_quote(code):
    """获取个股行情（新浪财经API - 最稳定）"""
    if code.startswith('6') or code.startswith('9'):
        symbol = f"sh{code}"
    elif code.startswith('0') or code.startswith('3'):
        symbol = f"sz{code}"
    elif code.startswith('4') or code.startswith('8'):
        symbol = f"bj{code}"
    else:
        symbol = f"sh{code}"

    url = f'https://hq.sinajs.cn/list={symbol}'
    sina_headers = {
        'User-Agent': 'Mozilla/5.0',
        'Referer': 'https://finance.sina.com.cn/',
    }
    r = requests.get(url, headers=sina_headers, timeout=15)
    text = r.text.strip()
    if '="' not in text or text.endswith('="";'):
        print(f"❌ 未找到: {code}")
        return

    data = text.split('="')[1].rstrip('";').split(',')
    if len(data) < 32:
        print(f"❌ 解析失败: {code}")
        return

    name = data[0]
    price = float(data[3])
    pre_close = float(data[2])
    change = price - pre_close
    change_pct = (change / pre_close * 100) if pre_close > 0 else 0
    arrow = "🔴" if change_pct < 0 else "🟢" if change_pct > 0 else "⚪"
    sign = "+" if change_pct > 0 else ""

    print(f"📈 {name} ({code})")
    print(f"更新: {data[30]} {data[31]}")
    print(f"  最新价: {price:.2f}  {arrow} {sign}{change_pct:.2f}%")
    print(f"  开盘: {float(data[1]):.2f}  最高: {float(data[4]):.2f}  最低: {float(data[5]):.2f}")
    print(f"  成交量: {float(data[8])/10000:.0f}万股  成交额: {float(data[9])/100000000:.2f}亿")

def search_stock(keyword):
    """搜索股票"""
    url = 'https://searchapi.eastmoney.com/api/suggest/get'
    params = {'input': keyword, 'type': 14, 'token': 'D43BF722C8E33BDC906FB84D85E326E8', 'count': 10}
    r = requests.get(url, params=params, headers=HEADERS, timeout=15)
    data = r.json()
    if data.get('QuotationCodeTable', {}).get('Data'):
        print(f"🔍 搜索 '{keyword}':")
        for item in data['QuotationCodeTable']['Data']:
            print(f"  {item.get('Name', '')} ({item.get('Code', '')}) - {item.get('SecurityTypeName', '')}")

def get_kline(code, days=30):
    """获取K线数据"""
    import akshare as ak
    df = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
    df = df.tail(days)
    print(f"📉 {code} 近{days}日K线")
    for _, row in df.iterrows():
        sign = "+" if row['涨跌幅'] > 0 else ""
        print(f"{row['日期']} {row['开盘']:>8.2f} {row['收盘']:>8.2f} {row['最高']:>8.2f} {row['最低']:>8.2f} {sign}{row['涨跌幅']:>6.2f}%")

def get_hot():
    """热门股票（新浪财经API）"""
    sina_headers = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://finance.sina.com.cn/'}
    hot_codes = [
        'sh600519', 'sh601318', 'sz000858', 'sh600036', 'sz002594',
        'sh601398', 'sh600276', 'sz000333', 'sh688981', 'sz300750',
        'sh601012', 'sz002475', 'sh600031', 'sz000001', 'sh601166',
    ]
    url = f'https://hq.sinajs.cn/list={",".join(hot_codes)}'
    r = requests.get(url, headers=sina_headers, timeout=15)
    stocks = []
    for line in r.text.strip().split('\n'):
        if '="' not in line: continue
        symbol = line.split('_')[2].split('=')[0]
        data = line.split('="')[1].rstrip('";').split(',')
        if len(data) < 10: continue
        price = float(data[3])
        pre_close = float(data[2])
        change_pct = ((price - pre_close) / pre_close * 100) if pre_close > 0 else 0
        stocks.append((data[0], symbol[2:], price, change_pct, float(data[9])))
    stocks.sort(key=lambda x: x[3], reverse=True)
    print("🔥 热门股票")
    for i, (name, code, price, cp, amt) in enumerate(stocks[:15], 1):
        arrow = "🟢" if cp > 0 else "🔴"
        sign = "+" if cp > 0 else ""
        print(f"{i:>3} {arrow} {name:<6} {code:<8} {price:>8.2f} {sign}{cp:>6.2f}% {amt/1e8:>8.2f}亿")

def get_board():
    """板块行情"""
    import akshare as ak
    df = ak.stock_board_industry_name_em()
    print("📊 行业板块")
    for i, (_, row) in enumerate(df.head(15).iterrows(), 1):
        change = row.get('涨跌幅', 0)
        arrow = "🟢" if change > 0 else "🔴"
        sign = "+" if change > 0 else ""
        print(f"{i:>3} {arrow} {row.get('板块名称', ''):<10} {sign}{change:>6.2f}%")

def get_news():
    """财经新闻"""
    url = 'https://np-listapi.eastmoney.com/comm/web/getNewsByColumns'
    params = {'columns': '74', 'pageSize': 10, 'listId': '', 'type': 1}
    r = requests.get(url, params=params, headers=HEADERS, timeout=15)
    data = r.json()
    print("📰 财经要闻")
    for item in data.get('data', {}).get('list', [])[:10]:
        print(f"  • {item.get('title', '')}  {item.get('showTime', '')}")

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1].lower()
    if cmd == 'index': get_index()
    elif cmd == 'quote' and len(sys.argv) > 2: get_quote(sys.argv[2])
    elif cmd == 'search' and len(sys.argv) > 2: search_stock(sys.argv[2])
    elif cmd == 'kline' and len(sys.argv) > 2: get_kline(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 30)
    elif cmd == 'hot': get_hot()
    elif cmd == 'board': get_board()
    elif cmd == 'news': get_news()
    else: print(__doc__)

if __name__ == '__main__':
    main()
