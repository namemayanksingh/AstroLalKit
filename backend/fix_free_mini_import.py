from pathlib import Path
p=Path(__file__).parent.parent/'backend'/'app.py'
t=p.read_text(encoding='utf-8')
t=t.replace("  from chart_engine import chart\n  facts=chart", "  import sys\n  sys.path.insert(0,str(ROOT))\n  from chart_engine import chart\n  facts=chart",1)
p.write_text(t,encoding='utf-8')
