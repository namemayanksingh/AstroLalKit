from pathlib import Path
p=Path(__file__).parent/'account-demo.html'
t=p.read_text(encoding='utf-8')
t=t.replace("$('approveTest').onclick=async()=>{try{const j=await call('/test/reports/'+encodeURIComponent($('reportId').value)+'/approve-review','POST',{});show('paymentStatus',j);$('payTest').disabled=false}catch(e){show('paymentStatus','Review gate failed: '+e.message)}};", "$('approveTest').onclick=async()=>{try{const j=await call('/test/reports/'+encodeURIComponent($('reportId').value)+'/approve-review','POST',{});show('paymentStatus',j);$('payTest').disabled=false}catch(e){show('paymentStatus','Test review gate unavailable. This local staging currently has no provider test key. '+e.message)}};")
p.write_text(t,encoding='utf-8')
