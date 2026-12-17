# waits until no other Remotion render is using the 1 GB card (at most 40 min)
for ($i = 0; $i -lt 120; $i++) {
  $busy = Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.CommandLine -like '*remotion-cli.js*render*' }
  if (-not $busy) { exit 0 }
  Start-Sleep -Seconds 20
}
exit 1
