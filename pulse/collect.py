"""Pulse public metadata collector. Python standard library and Node.js."""
import concurrent.futures as futures
import datetime as dt
import email.utils
import html
import json
from pathlib import Path
import re
import sys
import os
import subprocess
import time
import urllib.parse as url
import urllib.request as http
import xml.etree.ElementTree as ET

FEEDS = {
    "BBC World": ("World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    "BBC Business": ("Business", "https://feeds.bbci.co.uk/news/business/rss.xml"),
    "Ars Technica": ("Tech", "https://feeds.arstechnica.com/arstechnica/index"),
    "TechCrunch": ("Tech", "https://techcrunch.com/feed/"),
    "The Verge": ("Tech", "https://www.theverge.com/rss/index.xml"),
    "ScienceDaily": ("Science", "https://www.sciencedaily.com/rss/top/science.xml"),
    "NASA": ("Science", "https://www.nasa.gov/feed/"),
    "Al Jazeera": ("World", "https://www.aljazeera.com/xml/rss/all.xml"),
}
for tag in ("front_page","ask_hn","show_hn"):
    FEEDS["HN "+tag.split("_")[0].title()]=("Builders","https://hn.algolia.com/api/v1/search_by_date?tags="+tag+"&hitsPerPage=70")
for label in ("bug","enhancement"):
    query=url.urlencode(dict(q="is:issue is:open label:"+label+" comments:>3 created:>"+str(dt.date.today()-dt.timedelta(days=6)),sort="updated",per_page=60))
    FEEDS["GitHub "+label]=("Issues","https://api.github.com/search/issues?"+query)

def stamp(value):
    try:
        return int(email.utils.parsedate_to_datetime(value).timestamp())
    except Exception:
        return int(dt.datetime.fromisoformat(value.replace('Z','+00:00')).timestamp())

def parse(source,group,data):
    if source.startswith("HN "):
        for x in json.loads(data)["hits"]:
            yield x.get("title"),"https://news.ycombinator.com/item?id="+x["objectID"],x["created_at"],x.get("num_comments") or 0
    elif group=="Issues":
        for x in json.loads(data)["items"]:
            if not x.get('locked'):
                yield x["title"],x["html_url"],x["created_at"],x["comments"]
    else:
        root=ET.fromstring(data)
        for item in root.findall(".//item")+root.findall("{*}entry"):
            link=item.find('{*}link')
            if link is None: continue
            yield item.findtext('{*}title'),link.get("href") or link.text,item.findtext('pubDate') or item.findtext('{*}published') or item.findtext('{*}updated'),0

def fetch(source):
    group,endpoint=FEEDS[source]
    req=http.Request(endpoint,headers={'User-Agent':'FreeCodePulse/1.0 (+https://freecode.fun/pulse/)'})
    with http.urlopen(req,timeout=12) as r:
        data=r.read(3000000)
    rows=[]
    for title,link,when,comments in parse(source,group,data):
        try:
            t=stamp(when)
            title=' '.join(html.unescape(title).split())[:205]
            u=url.urlsplit(link)
            if u.scheme!='https' or not u.hostname or u.username or not 8<=len(title) or len(link)>600: continue
            if not time.time()-604800<t<time.time()+300: continue
            rows.append(dict(title=title,url=link.split('#')[0],t=t,source=source,group=group,comments=comments))
        except (ValueError,TypeError,AttributeError,OverflowError):
            continue
    return rows[:60]

def build(old):
    now=int(time.time())
    items={x['url']:x for x in old.get('items',[]) if now-x['t']<604800}
    status={}
    with futures.ThreadPoolExecutor(max_workers=7) as pool:
        jobs={pool.submit(fetch,s):s for s in FEEDS}
        for job in futures.as_completed(jobs):
            source=jobs[job]
            try:
                rows=job.result()
                for row in rows: items[row['url']]=row
                status[source]=len(rows)
            except Exception as e:
                status[source]=0
                print(source,type(e).__name__,getattr(e,'code',''))
    print(status)
    if sum(n>0 for n in status.values())<2 or not any(n and FEEDS[k][0] in ('Tech','World','Science','Business') for k,n in status.items()):
        raise RuntimeError('No news quorum. Keeping previous snapshot.')
    seen=set()
    counts={}
    result=[]
    for item in sorted(items.values(),key=lambda x:(-x['t'],x['url'])):
        key=re.sub(r'\W','',item['title'].casefold())
        source=item['source']
        if not key or key in seen or counts.get(source,0)>=100: continue
        seen.add(key)
        counts[source]=counts.get(source,0)+1
        result.append(item)
    return dict(version=1,updated=now,sources=dict(sorted(status.items())),items=result)

def publish(out):
    old=json.loads(out.read_text()) if out.exists() else {}
    snapshot=build(old)
    script="""import fs from 'node:fs'
import {rankedSnapshot} from './rank.mjs'
console.log(JSON.stringify(rankedSnapshot(JSON.parse(fs.readFileSync(0,'utf8')))))"""
    rankings=json.loads(subprocess.run(
        ['node','--input-type=module','-e',script], cwd=Path(__file__).resolve().parent,
        input=json.dumps(snapshot), text=True, capture_output=True, check=True, timeout=40
    ).stdout)
    previous={x['url'] for x in old.get('items',[])}
    added=sum(x['url'] not in previous for x in snapshot['items'])
    if rankings['at']!=snapshot['updated'] or any(
        sum(g['bins'])!=len(g['refs']) for g in rankings['topics']
    ):
        raise RuntimeError('Ranking consistency check failed')
    event=os.environ.get('GITHUB_EVENT_NAME','local')
    attempt=int(os.environ.get('GITHUB_RUN_ATTEMPT','1'))
    run=dict(id=os.environ.get('GITHUB_RUN_ID',''),event=event,attempt=attempt,added=added,
             updated=snapshot['updated'],items=len(snapshot['items']),
             topics=len(rankings['topics']),feeds=sum(bool(n) for n in snapshot['sources'].values()))
    snapshot['rankings']=rankings
    snapshot['runs']=[run]+old.get('runs',[])[:95]
    print('Pulse',run)
    tmp=out.with_suffix('.pending')
    tmp.write_text(json.dumps(snapshot,ensure_ascii=False,separators=(',',':')))
    tmp.replace(out)

if __name__=='__main__':
    publish(Path(sys.argv[1]))
