from pathlib import Path
p=Path('app.py');s=p.read_text()
s=s.replace("@app.route('/api/<path:path>',methods=['OPTIONS'])\ndef api_preflight(path):\n return ('',204)\n", "@app.before_request\ndef api_options_preflight():\n if request.method=='OPTIONS' and request.path.startswith('/api/'):\n  return ('',204)\n")
p.write_text(s)
