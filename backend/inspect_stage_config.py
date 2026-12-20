from pathlib import Path
p=Path('.env')
print('backend .env exists:',p.exists())
if p.exists():
 names=[]
 for line in p.read_text(errors='ignore').splitlines():
  line=line.strip()
  if line and not line.startswith('#') and '=' in line:
   k,v=line.split('=',1)
   names.append((k.strip(),bool(v.strip())))
 print('configured variables (name, value-present):',names)
