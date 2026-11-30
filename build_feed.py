#!/usr/bin/env python3
"""Build feed.xml (podcast RSS for Spotify / Apple) and index.html from episodes/*.json.

Each episode is episodes/YYYY-MM-DD.mp3 + episodes/YYYY-MM-DD.json:
  {"title": "...", "description": "...", "duration": 612}
Usage:
  python3 build_feed.py               # rebuild feed.xml + index.html
  python3 build_feed.py --keep 60     # also delete episodes older than the newest 60
"""
import json, os, sys, glob, html
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
BASE = CFG["base_url"].rstrip("/") + "/"
TPE = timezone(timedelta(hours=8))
x = lambda s: html.escape(str(s), quote=True)

keep = None
if "--keep" in sys.argv:
    keep = int(sys.argv[sys.argv.index("--keep") + 1])

eps = []
for j in sorted(glob.glob(os.path.join(HERE, "episodes", "*.json")), reverse=True):
    date = os.path.basename(j)[:-5]
    mp3 = j[:-5] + ".mp3"
    if not os.path.exists(mp3):
        continue
    meta = json.load(open(j, encoding="utf-8"))
    eps.append((date, mp3, j, meta))

if keep is not None:
    for date, mp3, j, _ in eps[keep:]:
        os.remove(mp3); os.remove(j)
    eps = eps[:keep]

items = []
for date, mp3, _, m in eps:
    pub = datetime.strptime(date[:10], "%Y-%m-%d").replace(hour=7, minute=50 if len(date) == 10 else 55, tzinfo=TPE)
    url = f"{BASE}episodes/{date}.mp3"
    d = int(m.get("duration", 0))
    items.append(f"""    <item>
      <title>{x(m['title'])}</title>
      <description>{x(m.get('description', ''))}</description>
      <itunes:summary>{x(m.get('description', ''))}</itunes:summary>
      <enclosure url="{x(url)}" length="{os.path.getsize(mp3)}" type="audio/mpeg"/>
      <guid isPermaLink="false">kuma-chunjiao-ai-{date}</guid>
      <pubDate>{format_datetime(pub)}</pubDate>
      <itunes:duration>{d // 3600:02d}:{d % 3600 // 60:02d}:{d % 60:02d}</itunes:duration>
      <itunes:episodeType>full</itunes:episodeType>
      <itunes:explicit>false</itunes:explicit>
    </item>""")

now = format_datetime(datetime.now(TPE))
feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:podcast="https://podcastindex.org/namespace/1.0">
  <channel>
    <title>{x(CFG['title'])}</title>
    <link>{x(BASE)}</link>
    <atom:link href="{x(BASE)}feed.xml" rel="self" type="application/rss+xml"/>
    <language>zh-tw</language>
    <description>{x(CFG['description'])}</description>
    <itunes:summary>{x(CFG['description'])}</itunes:summary>
    <itunes:author>{x(CFG['author'])}</itunes:author>
    <itunes:owner><itunes:name>{x(CFG['author'])}</itunes:name><itunes:email>{x(CFG['email'])}</itunes:email></itunes:owner>
    <itunes:image href="{x(BASE)}cover.jpg"/>
    <image><url>{x(BASE)}cover.jpg</url><title>{x(CFG['title'])}</title><link>{x(BASE)}</link></image>
    <itunes:category text="Technology"/>
    <itunes:category text="News"><itunes:category text="Tech News"/></itunes:category>
    <itunes:explicit>false</itunes:explicit>
    <itunes:type>episodic</itunes:type>
    <podcast:locked>no</podcast:locked>
    <lastBuildDate>{now}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
open(os.path.join(HERE, "feed.xml"), "w", encoding="utf-8").write(feed)

rows = "\n".join(
    f'<li><b>{x(m["title"])}</b><br><audio controls preload="none" src="episodes/{d}.mp3"></audio></li>'
    for d, _, _, m in eps)
page = f"""<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{x(CFG['title'])}</title>
<link rel="alternate" type="application/rss+xml" href="feed.xml">
<style>body{{font-family:system-ui,'Noto Sans TC',sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem;background:#FFF8E7;color:#2B2118}}
img{{width:240px;border-radius:16px;border:4px solid #2B2118}}li{{margin:1rem 0;list-style:none}}audio{{width:100%}}</style></head>
<body><img src="cover.jpg" alt="封面"><h1>{x(CFG['title'])}</h1><p>{x(CFG['description'])}</p>
<p><a href="feed.xml">RSS feed</a></p><ul>{rows}</ul></body></html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
print(f"feed.xml: {len(eps)} episodes")
