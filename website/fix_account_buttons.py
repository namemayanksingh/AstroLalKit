from pathlib import Path
p=Path(__file__).parent/'account-demo.html'
t=p.read_text(encoding='utf-8')
t=t.replace("$('saveIntake').disabled=false}catch(e){show('profileStatus',e.message)}};", "$('saveIntake').disabled=!$('consent').checked}catch(e){show('profileStatus',e.message)}};")
t=t.replace("$('approveTest').disabled=true;$('payTest').disabled=true;$('approveTest').disabled=true;$('payTest').disabled=true", "$('approveTest').disabled=true;$('payTest').disabled=true")
t=t.replace("$('buildReport').disabled=false;$('freeMini').disabled=false;$('approveTest').disabled=true;$('payTest').disabled=true", "$('buildReport').disabled=false;$('freeMini').disabled=false;$('approveTest').disabled=true;$('payTest').disabled=true")
t=t.replace("$('buildReport').onclick=async()=>{try{const j=await call('/reports/build','POST',{profile_id:profileId});reportId=j.report.report_id;$('reportId').value=reportId;show('readingStatus',j);show('waStatus','Draft built privately. Review status: '+j.report.status+'; no payment entitlement or external delivery.');$('approveTest').disabled=false}catch(e){show('readingStatus',e.message)}};", "$('buildReport').onclick=async()=>{try{const j=await call('/reports/build','POST',{profile_id:profileId});reportId=j.report.report_id;$('reportId').value=reportId;show('readingStatus',j);show('waStatus','Draft built privately. Review status: '+j.report.status+'; no payment entitlement or external delivery.');$('approveTest').disabled=false}catch(e){show('readingStatus',e.message)}};")
p.write_text(t,encoding='utf-8')
