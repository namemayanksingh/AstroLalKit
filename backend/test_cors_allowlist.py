import app as backend

def test_cors_exact_allowlist_only(monkeypatch):
    monkeypatch.setenv('LKL_ALLOWED_ORIGINS','https://stage.example.com,https://website-r9vdfbcns-namemayanksingh-2334.vercel.app')
    c=backend.app.test_client()
    ok=c.get('/api/health',headers={'Origin':'https://stage.example.com'})
    assert ok.headers.get('Access-Control-Allow-Origin')=='https://stage.example.com'
    denied=c.get('/api/health',headers={'Origin':'https://attacker.vercel.app'})
    assert denied.headers.get('Access-Control-Allow-Origin') is None
    denied_suffix=c.get('/api/health',headers={'Origin':'https://website-r9vdfbcns-namemayanksingh-2334.vercel.app.attacker.test'})
    assert denied_suffix.headers.get('Access-Control-Allow-Origin') is None
    pre=c.options('/api/auth/otp/request',headers={'Origin':'https://attacker.vercel.app'})
    assert pre.status_code==204 and pre.headers.get('Access-Control-Allow-Origin') is None
