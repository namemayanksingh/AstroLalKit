$ws = New-Object -ComObject WScript.Shell
$ws.AppActivate('Microsoft Edge') | Out-Null
Start-Sleep -Seconds 1
$ws.SendKeys('^l')
$ws.SendKeys('file:///C:/Users/Mayank/Desktop/AstroLalKitab/website/razorpay-test-checkout.html')
$ws.SendKeys('{ENTER}')
Start-Sleep -Seconds 5
$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$bmp = New-Object System.Drawing.Bitmap($bounds.Width, $bounds.Height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
$bmp.Save('C:\Users\Mayank\Desktop\AstroLalKitab\backend\checkout-screen2.png')
$g.Dispose(); $bmp.Dispose()
