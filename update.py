"""Collect recruitment news headlines, not verified vacancies, from Google News RSS."""
import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path
queries=['Rajasthan government recruitment vacancy RSSB RPSC आवेदन','Rajasthan police recruitment vacancy भर्ती','Rajasthan high court recruitment vacancy','Rajasthan railway SSC recruitment vacancy']
items=[]; seen=set(); success=0
for q in queries:
    url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+' when:7d','hl':'hi','gl':'IN','ceid':'IN:hi'})
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=35) as r: root=ET.fromstring(r.read())
        success+=1
        for item in root.findall('./channel/item')[:12]:
            title=item.findtext('title',''); link=item.findtext('link','')
            if not title or not link.startswith('https://') or title in seen: continue
            seen.add(title); items.append({'title':title,'url':link,'source':item.findtext('source','Google News'),'date':item.findtext('pubDate','')})
    except Exception as e: print('Feed failed:',q,e)
if not success: raise SystemExit('All feeds failed; keeping previous data')
now=datetime.now(timezone(timedelta(hours=5,minutes=30))).strftime('%d-%m-%Y %H:%M IST')
Path('data/jobs.json').write_text(json.dumps({'updated':now,'items':items},ensure_ascii=False,indent=2),encoding='utf-8')
