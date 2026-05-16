#!/usr/bin/env python3
"""
A股数据查询工具 - 基于 AKShare + 东方财富 API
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
    """获取主要指数行情"""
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
    print(f"{'指数名称':<10} {'最新价':>10} {'涨跌幅':>8} {'涨跌额':>10} {'成交量(亿)':>10}")
    print("-" * 60)
    
    for item in data['data']['diff']:
        name = item['f14']
        price = item['f2']
        change_pct = item['f3']
        change = item['f4']
        volume = item.get('f5', 0) / 100000000
        
        arrow = "🔴" if change_pct < 0 else "🟢" if change_pct > 0 else "⚪"
        sign = "+" if change_pct > 0 else ""
        print(f"{arrow} {name:<8} {price:>10.2f} {sign}{change_pct:>6.2f}% {sign}{change:>8.2f} {volume:>10.2f}")


def get_quote(code):
    """获取个股行情（使用新浪财经API）"""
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
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://finance.sina.com.cn/',
    }
    r = requests.get(url, headers=sina_headers, timeout=15)
    
    text = r.text.strip()
    if '="' not in text or text.endswith('="";'):
        print(f"❌ 未找到股票: {code}")
        return
    
    data = text.split('="')[1].rstrip('";').split(',')
    if len(data) < 32:
        print(f"❌ 数据解析失败: {code}")
        return
    
    name = data[0]
    open_price = float(data[1])
    pre_close = float(data[2])
    price = float(data[3])
    high = float(data[4])
    low = float(data[5])
    volume = float(data[8])
    amount = float(data[9])
    date_str = data[30]
    time_str = data[31]
    
    change = price - pre_close
    change_pct = (change / pre_close * 100) if pre_close > 0 else 0
    
    arrow = "🔴" if change_pct < 0 else "🟢" if change_pct > 0 else "⚪"
    sign = "+" if change_pct > 0 else ""
    
    print(f"📈 {name} ({code})")
    print(f"更新时间: {date_str} {time_str}")
    print("-" * 40)
    print(f"  最新价: {price:.2f}  {arrow} {sign}{change_pct:.2f}% ({sign}{change:.2f})")
    print(f"  开盘价: {open_price:.2f}")
    print(f"  最高价: {high:.2f}")
    print(f"  最低价: {low:.2f}")
    print(f"  昨收价: {pre_close:.2f}")
    print(f"  成交量: {volume/10000:.0f} 万股")
    print(f"  成交额: {amount/100000000:.2f} 亿")
    
    try:
        import akshare as ak
        info_df = ak.stock_individual_info_em(symbol=code)
        info = dict(zip(info_df['item'], info_df['value']))
        if '行业' in info:
            print(f"  行业: {info['行业']}")
        if '总市值' in info:
            print(f"  总市值: {float(info['总市值'])/100000000:.2f} 亿")
    except:
        pass


def search_stock(keyword):
    """搜索股票"""
    try:
        url = 'https://searchapi.eastmoney.com/api/suggest/get'
        params = {
            'input': keyword,
            'type': 14,
            'token': 'D43BF722C8E33BDC906FB84D85E326E8',
            'count': 10,
        }
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        data = r.json()
        
        if data.get('QuotationCodeTable', {}).get('Data'):
            print(f"🔍 搜索 '{keyword}' 的结果:")
            print("-" * 50)
            for item in data['QuotationCodeTable']['Data']:
                code = item.get('Code', '')
                name = item.get('Name', '')
                type_desc = item.get('SecurityTypeName', '')
                print(f"  {name} ({code}) - {type_desc}")
        else:
            print(f"未找到 '{keyword}' 相关股票")
    except Exception as e:
        print(f"搜索失败: {e}")


def get_kline(code, days=30):
    """获取K线数据"""
    import akshare as ak
    try:
        df = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
        df = df.tail(days)
        
        print(f"📉 {code} 近{days}日K线数据")
        print("-" * 70)
        print(f"{'日期':<12} {'开盘':>8} {'收盘':>8} {'最高':>8} {'最低':>8} {'涨跌幅':>8} {'成交量(万手)':>12}")
        print("-" * 70)
        
        for _, row in df.iterrows():
            date = row['日期']
            open_p = row['开盘']
            close_p = row['收盘']
            high_p = row['最高']
            low_p = row['最低']
            change = row['涨跌幅']
            vol = row['成交量'] / 10000
            
            sign = "+" if change > 0 else ""
            print(f"{date} {open_p:>8.2f} {close_p:>8.2f} {high_p:>8.2f} {low_p:>8.2f} {sign}{change:>6.2f}% {vol:>12.2f}")
    except Exception as e:
        print(f"获取K线失败: {e}")


def get_hot():
    """获取热门股票（使用新浪财经API）"""
    sina_headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://finance.sina.com.cn/',
    }
    
    hot_codes = [
        'sh600519', 'sh601318', 'sz000858', 'sh600036', 'sz002594',
        'sh601398', 'sh600276', 'sz000333', 'sh688981', 'sz300750',
        'sh601012', 'sz002475', 'sh600031', 'sz000001', 'sh601166',
        'sz002714', 'sh600585', 'sz000651', 'sh601888', 'sz300059',
    ]
    
    url = f'https://hq.sinajs.cn/list={",".join(hot_codes)}'
    r = requests.get(url, headers=sina_headers, timeout=15)
    
    print("🔥 热门股票实时行情")
    print(f"更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 70)
    print(f"{'序号':<4} {'名称':<8} {'代码':<8} {'最新价':>8} {'涨跌幅':>8} {'成交额(亿)':>10}")
    print("-" * 70)
    
    stocks = []
    for line in r.text.strip().split('\n'):
        if '="' not in line:
            continue
        symbol = line.split('_')[2].split('=')[0]
        data = line.split('="')[1].rstrip('";').split(',')
        if len(data) < 10:
            continue
        
        name = data[0]
        code = symbol[2:]
        price = float(data[3])
        pre_close = float(data[2])
        amount = float(data[9])
        
        change_pct = ((price - pre_close) / pre_close * 100) if pre_close > 0 else 0
        stocks.append((name, code, price, change_pct, amount))
    
    stocks.sort(key=lambda x: x[3], reverse=True)
    
    for i, (name, code, price, change_pct, amount) in enumerate(stocks[:20], 1):
        sign = "+" if change_pct > 0 else ""
        arrow = "🟢" if change_pct > 0 else "🔴"
        print(f"{i:>3}  {arrow} {name:<6} {code:<8} {price:>8.2f} {sign}{change_pct:>6.2f}% {amount/100000000:>10.2f}")


def get_board():
    """获取板块行情（使用AKShare）"""
    try:
        import akshare as ak
        df = ak.stock_board_industry_name_em()
        
        print("📊 行业板块行情")
        print(f"更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 60)
        print(f"{'排名':<4} {'板块名称':<12} {'涨跌幅':>8} {'总市值(亿)':>12}")
        print("-" * 60)
        
        for i, (_, row) in enumerate(df.head(20).iterrows(), 1):
            name = row.get('板块名称', '')
            change = row.get('涨跌幅', 0)
            total_mv = row.get('总市值', 0)
            
            if isinstance(total_mv, (int, float)):
                total_mv_str = f"{total_mv/100000000:.0f}"
            else:
                total_mv_str = str(total_mv)
            
            sign = "+" if change > 0 else ""
            arrow = "🟢" if change > 0 else "🔴"
            print(f"{i:>3}  {arrow} {name:<10} {sign}{change:>6.2f}% {total_mv_str:>12}")
    except Exception as e:
        print(f"获取板块失败: {e}")


def get_news():
    """获取财经要闻"""
    url = 'https://np-listapi.eastmoney.com/comm/web/getNewsByColumns'
    params = {
        'columns': '74',
        'pageSize': 10,
        'listId': '',
        'type': 1,
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        data = r.json()
        
        print("📰 财经要闻")
        print("-" * 60)
        
        for item in data.get('data', {}).get('list', [])[:10]:
            title = item.get('title', '')
            time_str = item.get('showTime', '')
            art_code = item.get('art_code', '')
            url_link = f"https://finance.eastmoney.com/a/{art_code}.html" if art_code else ''
            print(f"  • {title}")
            print(f"    {time_str}  {url_link}")
            print()
    except Exception as e:
        print(f"获取新闻失败: {e}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    
    cmd = sys.argv[1].lower()
    
    if cmd == 'index':
        get_index()
    elif cmd == 'quote' and len(sys.argv) > 2:
        get_quote(sys.argv[2])
    elif cmd == 'search' and len(sys.argv) > 2:
        search_stock(sys.argv[2])
    elif cmd == 'kline' and len(sys.argv) > 2:
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 30
        get_kline(sys.argv[2], days)
    elif cmd == 'hot':
        get_hot()
    elif cmd == 'board':
        get_board()
    elif cmd == 'news':
        get_news()
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
