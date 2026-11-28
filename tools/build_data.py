"""Rebuild monitor/data/watchlist.json: 1y daily closes (Yahoo), fundamentals (Finnhub), analyst targets (targets.json)."""
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get('FINNHUB_KEY') or 'd7g12c1r01qqb8rhuptgd7g12c1r01qqb8rhupu0'
SECTORS = {
 'Technology': ['GOOGL','MSFT','AMZN','META','AAPL','ANT','ORCL','NFLX','BSP'], 'Aerospace': ['SPCX','GE','RKLB'], 'Defense': ['RTX','PLTR','LMT'],
 'Financials': ['JPM','AXP','V','MA','GS'], 'Industrial/Consumer': ['COST','WMT','BRK.B','ETN','GEV','CAT','PWR','LEN','DHI','DAL','M','NYT'],
 'Materials': ['FCX'], 'Semiconductor': ['NVDA','AMD','AVGO','MRVL'], 'Semi manufacturing': ['AMAT','TSM','ASML','LRCX','KLAC'],
 'Telecom': ['CIEN','ANET','COHR'], 'Memory': ['MU','SNDK','DRAM','WDC','STX'], 'Healthcare/Bio/Pharma': ['LLY','ISRG','ALNY','SYK','BSX','VRTX'],
 'Cyber': ['CRWD','PANW','ZS','FTNT'], 'Energy': ['CEG','BE','VRT','VST','NRG','TLN'], '3X leveraged': ['TECL','SOXL','TQQQ'],
}
TAGS = {'BE': 'Higher risk', 'VRT': 'Higher risk', 'RKLB': 'Higher risk', 'SYK': 'Medical devices', 'TECL': '3x tech ETF', 'SOXL': '3x semis ETF', 'TQQQ': '3x Nasdaq-100 ETF', 'DRAM': 'Memory ETF'}
# Names added beyond the user's own watchlist: 'idea' = similar name, 'berkshire' = recent Berkshire buy (13F).
SOURCE = {s: 'idea' for s in ['ORCL','NFLX','GE','RKLB','LMT','PWR','MRVL','ASML','LRCX','KLAC','ANET','COHR','WDC','STX','BSX','VRTX','ZS','FTNT','NRG','TLN']}
SOURCE.update({s: 'berkshire' for s in ['BSP','LEN','DHI','DAL','M','NYT']})
BERKSHIRE = {'GOOGL': 'Q2 2026: stake raised 83%', 'BSP': 'Q3 2026: new stake, added again in October', 'LEN': 'Q3 2026: biggest add (shares roughly doubled)',
             'DAL': 'Q3 2026: shares up about 12%', 'M': 'Q2 and Q3 2026: stake more than doubled, then added again', 'NYT': 'Q2 2026: stake up about 4%', 'DHI': 'Q2 2026: new small position'}
BERKSHIRE_SOLD = {'V': 'Berkshire sold its whole Visa stake in Q2 2026.', 'MA': 'Berkshire sold its whole Mastercard stake in Q2 2026.'}
ETF = {'TECL', 'SOXL', 'TQQQ', 'DRAM'}
def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)
        except Exception as e:
            if i == 2: print('fail', url.split('?')[0], e, file=sys.stderr); return None
            time.sleep(2)
targets = json.load(open(os.path.join(HERE, 'targets.json')))
out = []
for sector, syms in SECTORS.items():
    for s in syms:
        y = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s.replace('.', '-')}?range=1y&interval=1d")
        res = y['chart']['result'][0]; meta = res['meta']
        pairs = [(t, c) for t, c in zip(res['timestamp'], res['indicators']['quote'][0]['close']) if c]
        m = (get(f'https://finnhub.io/api/v1/stock/metric?symbol={s}&metric=all&token={KEY}') or {}).get('metric', {})
        time.sleep(1.1)
        g = lambda k: m.get(k)
        tg = targets.get(s)
        if tg and not (0.4 <= tg[0] / pairs[-1][1] <= 3.5):
            print('dropping mismatched target', s, tg[0], pairs[-1][1], file=sys.stderr); tg = None
        out.append({
            'symbol': s, 'name': meta.get('longName') or meta.get('shortName') or s, 'sector': sector, 'tag': TAGS.get(s, ''),
            'etf': s in ETF, 'source': SOURCE.get(s, 'watchlist'), 'berkshire': BERKSHIRE.get(s, ''), 'berkshire_sold': BERKSHIRE_SOLD.get(s, ''),
            'closes': [round(c, 2) for _, c in pairs], 'last_date': time.strftime('%Y-%m-%d', time.gmtime(pairs[-1][0])),
            'high_52w': round(max(c for _, c in pairs), 2), 'low_52w': round(min(c for _, c in pairs), 2), 'bars': len(pairs),
            'pe_ttm': g('peTTM'), 'fwd_pe': g('forwardPE'), 'peg': g('forwardPEG'),
            'rev_growth': (g('revenueGrowthQuarterlyYoy') / 100) if g('revenueGrowthQuarterlyYoy') is not None else None,
            'eps_growth': (g('epsGrowthTTMYoy') / 100) if g('epsGrowthTTMYoy') is not None else None,
            'net_margin': (g('netProfitMarginTTM') / 100) if g('netProfitMarginTTM') is not None else None,
            'mcap_b': (g('marketCapitalization') / 1000) if g('marketCapitalization') else None, 'beta': g('beta'),
            'target': tg[0] if tg else None, 'target_hi': tg[1] if tg else None, 'target_lo': tg[2] if tg else None,
            'buy': tg[3] if tg else None, 'hold': tg[4] if tg else None, 'sell': tg[5] if tg else None,
        })
        print(s, len(pairs), out[-1]['name'], file=sys.stderr)
json.dump({'asof': time.strftime('%Y-%m-%d'), 'rows': out}, open(os.path.join(HERE, '..', 'data', 'watchlist.json'), 'w'), separators=(',', ':'))
