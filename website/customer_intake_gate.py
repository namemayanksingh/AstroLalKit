from pathlib import Path
p=Path(__file__).parent/'index.html';s=p.read_text(encoding='utf8')
s=s.replace('Create my free mini preview →','Request my free mini reading →')
s=s.replace('Your free mini reading begins here.','Start with a free mini reading.')
s=s.replace('Enter your birth details to request a chart-based mini reading. Your chart facts are calculated separately from source-cited traditional interpretation. We will only process the details with your consent and use them to prepare your requested reading.','Secure birth intake and private report delivery are being completed. Please do not enter birth details until this service is enabled. The reading will use separately calculated chart facts and source-cited traditional interpretation, with your explicit consent.')
s=s.replace('Birth details are personal information. Please submit only your own details or details you have permission to use. See our privacy notice for processing and retention.','Birth details are sensitive personal information. The secure intake form will be enabled only after encrypted storage, report access and privacy controls are ready.')
s=s.replace('<button class="btn" type="submit" id="submitBtn">Request my free mini reading →</button>','<button class="btn" type="submit" id="submitBtn" disabled>Secure intake not yet available</button>')
s=s.replace('<a href="bot-demo.html">Guided assistant</a>','')
p.write_text(s,encoding='utf8');print('Customer surface now avoids demo/preview claims and blocks birth-data entry until secure backend integration.')
