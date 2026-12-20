from pathlib import Path
p=Path(__file__).parent/'account-demo.html'
t=p.read_text(encoding='utf-8')
t=t.replace('Preview integration connected to the local test backend through a temporary Cloudflare tunnel. Simulated OTP only; no SMS or WhatsApp message is sent. Do not enter real birth details or use this demo as a production service. Data is stored in the local test database.','Staging workspace connected to the backend. Phone OTP is simulated and no SMS or WhatsApp is sent. Test checkout uses Razorpay test mode only; do not enter live payment details. Birth data is encrypted in the private test backend. This staging service is not production-ready.')
t=t.replace('Account • Reading • Bot • WhatsApp delivery test','Account • Reading • Source-based astrology reflection')
t=t.replace('SIMULATED OTP issued; no message sent. Test code','Staging OTP generated; no message sent. Test code')
# add clear family management panel after profile status
anchor='<div class="status" id="profileStatus">No profile created.</div>'
extra=anchor+'<h3>Family access</h3><label>Invite member phone</label><input id="familyPhone" inputmode="numeric" placeholder="10-digit phone"><label>Access role</label><select id="familyRole"><option value="member">Member — own consented profile</option><option value="view">Viewer — view access only</option></select><button id="familyInvite">Create family invite</button><label>Invite ID to accept/revoke</label><input id="familyId"><button id="familyAccept">Accept invite (verified account + consent)</button><button id="familyRevoke">Revoke invite and family profile</button><div class="status" id="familyStatus">Family sharing starts only after member verifies phone and consents.</div>'
t=t.replace(anchor,extra)
# add family action handlers before theme action
marker="$('theme').onclick=()=>document.body.classList.toggle('dark-mode');"
handlers="""$('familyInvite').onclick=async()=>{try{const j=await call('/family/invite','POST',{phone:$('familyPhone').value,role:$('familyRole').value});$('familyId').value=j.invite_id;show('familyStatus',j)}catch(e){show('familyStatus',e.message)}};$('familyAccept').onclick=async()=>{try{show('familyStatus',await call('/family/accept','POST',{invite_id:$('familyId').value,consent:true}))}catch(e){show('familyStatus',e.message)}};$('familyRevoke').onclick=async()=>{try{show('familyStatus',await call('/family/revoke','POST',{invite_id:$('familyId').value}))}catch(e){show('familyStatus',e.message)}};"""+marker
t=t.replace(marker,handlers)
p.write_text(t,encoding='utf-8')
