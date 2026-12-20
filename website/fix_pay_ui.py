from pathlib import Path
p=Path(__file__).parent/'account-demo.html'
t=p.read_text(encoding='utf-8')
t=t.replace('id="approveTest" disabled>Test-only review gate','id="approveTest" disabled>Stage review gate (test only)')
t=t.replace('id="payTest" disabled>Pay with Razorpay test checkout','id="payTest" disabled>Pay with Razorpay test checkout')
t=t.replace("show('readingStatus',j);$('buildReport').disabled=false;$('freeMini').disabled=false", "show('readingStatus',j);$('buildReport').disabled=false;$('freeMini').disabled=false;$('approveTest').disabled=true;$('payTest').disabled=true")
t=t.replace("show('waStatus','Draft built privately. Review status: '+j.report.status+'; no payment entitlement or external delivery.')}catch(e){show('readingStatus',e.message)}};", "show('waStatus','Draft built privately. Review status: '+j.report.status+'; no payment entitlement or external delivery.');$('approveTest').disabled=false}catch(e){show('readingStatus',e.message)}};")
p.write_text(t,encoding='utf-8')
