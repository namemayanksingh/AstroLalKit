from pathlib import Path
root=Path(__file__).parent
fix={'â‚¹':'₹','Â·':'•','â€¢':'•','â€“':'–','â€”':'—','â†—':'→','â†’':'→','â†':'←','âœ“':'✓','âœ¦':'✦','â—Ž':'◉','â—':'◐','âŒ–':'⌖','âœ§':'✧','â€¦':'…','â€œ':'“','â€':'”','â€™':'’','â€˜':'‘'}
changed=[]
for p in root.rglob('*'):
 if p.is_file() and p.suffix.lower() in ('.html','.css','.js','.cjs','.md','.json') and 'review-screenshots' not in str(p):
  try:s=p.read_text(encoding='utf8')
  except:continue
  old=s
  for a,b in fix.items():s=s.replace(a,b)
  if s!=old:p.write_text(s,encoding='utf8');changed.append(str(p.relative_to(root)))
print('UTF-8 mojibake replacements applied:',changed)
