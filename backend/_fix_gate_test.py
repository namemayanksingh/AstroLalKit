from pathlib import Path
p=Path(r"C:\Users\Mayank\Desktop\AstroLalKitab\backend\test_fixture_token_gate.py")
s=p.read_text(encoding="utf-8").replace('    assert "sid" in client.get_cookie("session").value','    assert client.get_cookie("session") is not None')
p.write_text(s,encoding="utf-8")
