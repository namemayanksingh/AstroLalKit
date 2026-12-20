from pathlib import Path
p=Path(__file__).parent/'product-stage-qa.cjs'
t=p.read_text(encoding='utf-8')
t=t.replace("forbiddenCopy:/not yet available|demo|simulated|test mode|coming soon|under construction|opens at launch/i.test(body)", "forbiddenCopy:/not yet available|coming soon|under construction|opens at launch/i.test(body),disclosureCopy:/test payment|simulated WhatsApp|test checkout|staging service/i.test(body)")
t=t.replace("!a.forbiddenCopy&&!a.encodingBad", "!a.forbiddenCopy&&!a.encodingBad&&a.disclosureCopy")
p.write_text(t,encoding='utf-8')
