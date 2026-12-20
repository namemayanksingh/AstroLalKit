from pathlib import Path
p=Path(__file__).parent/'account-demo.html'
t=p.read_text(encoding='utf-8')
t=t.replace("$('buildReport').disabled=false;$('freeMini').disabled=false", "$('buildReport').disabled=false;$('freeMini').disabled=false;$('approveTest').disabled=true;$('payTest').disabled=true")
t=t.replace("const j=await call('/reports/build','POST',{profile_id:profileId});reportId=j.report.report_id;", "const j=await call('/reports/build','POST',{profile_id:profileId});reportId=j.report.report_id;")
t=t.replace("show('waStatus','Draft built privately. Review status: '+j.report.status+'; no payment entitlement or external delivery.');$('approveTest').disabled=false", "show('waStatus','Draft built privately. Review status: '+j.report.status+'; no payment entitlement or external delivery.');$('approveTest').disabled=false")
# change checkout tier values to exact backend catalog lowercase (mini, personal already)
p.write_text(t,encoding='utf-8')
