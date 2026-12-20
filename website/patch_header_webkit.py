from pathlib import Path
p=Path(__file__).parent/'index.html'
t=p.read_text(encoding='utf-8')
t=t.replace('header{position:sticky;top:0;z-index:50;background:#f8f0e3ed;backdrop-filter:blur(14px);border-bottom:1px solid #e5d7c480}', 'header{position:sticky;top:0;z-index:50;background:rgba(248,240,227,.72);backdrop-filter:blur(22px) saturate(165%);-webkit-backdrop-filter:blur(22px) saturate(165%);border-bottom:1px solid rgba(216,181,116,.26)}')
p.write_text(t,encoding='utf-8')
