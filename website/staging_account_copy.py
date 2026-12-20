from pathlib import Path
p=Path(__file__).parent/'account-demo.html'
t=p.read_text(encoding='utf-8')
t=t.replace('Preview integration connected to the local test backend through a temporary Cloudflare tunnel. Simulated OTP only; no SMS or WhatsApp message is sent. Do not enter real birth details or use this demo as a production service. Data is stored in the local test database.','Staging workspace connected to the backend. Phone OTP is simulated and no SMS or WhatsApp is sent. Test checkout uses Razorpay test mode only; no live payment. Birth data is encrypted in the private test backend. This staging service is not production-ready.')
t=t.replace('Account • Reading • Bot • WhatsApp delivery test','Account • Reading • Source-based astrology reflection')
t=t.replace('SIMULATED OTP issued; no message sent. Test code','Staging OTP issued; no message sent. Test code')
p.write_text(t,encoding='utf-8')
