import sys
sys.path.insert(0,r'C:\Users\Mayank\Desktop\AstroLalKitab\backend')
import app
with app.db() as c:
 c.execute("UPDATE reports SET status='review_pending' WHERE id='8cb866c6-ac25-4ee2-ae0a-d54585cd0bc8'")
 c.commit()
print('synthetic report restored to review_pending; synthetic paid flag removed')
