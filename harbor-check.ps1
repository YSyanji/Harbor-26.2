$ErrorActionPreference='Stop'
& .\py\python.exe harbor.py
if ($LASTEXITCODE) {exit 1}
& "$env:APPDATA\.minecraft\runtime\java-runtime-epsilon\bin\java.exe" '-DbundlerMainClass=net.minecraft.gametest.Main' -Xmx1G -jar server.jar --packs harbor-tests --tests harbor:check --universe harbor-world > harbor.log
if ($LASTEXITCODE) {exit 1}
$log=Get-Content logs/latest.log -Raw
foreach ($flag in 'MODELS','TABLE','BOARD','FULL','CROWD','SOLO','BUY','RENT','BUILD','HOMES','FUNDS','BUST','AUTH','PLAIN','THROW','FLIGHT','SETTLE','RESULT','ROLL','ONCE','TIMEOUT','SKIP','FINISH','DECK','RESHUFFLE','CHOICE_AUTH','GREEN','RED','SHIELD','BOOST','DISCOUNT','UPGRADE','DAMAGE','SALE','CLAIM','GIFT','SHARE','PORT','WIND','BRANCHES','CLEAN') {
    if ($log -notmatch "HARBOR_$flag") {throw "Missing marker $flag"}
}
foreach ($flag in 'NOSEAT','OPTIONS','EDITOR','CANCEL','DISCARD','FLOOR','SAVED','LATEJOIN','LOCKED','WAGE','QUOTE','RATE','SHORT','RETAIN','WAIT','CUSTOMTIME','DEFAULTS') {
    if ($log -notmatch "HARBOR_$flag\b") {throw "Missing marker $flag"}
}
foreach ($flag in 'OPEN','ORDER','FIRST','PICKAUTH','TIDE','REVEAL','DRAWONCE','HIDE','GUILD','AUTODRAW','SKIPOUT','REPEAT','ITEMS') {
    if ($log -notmatch "HARBOR_$flag\b") {throw "Missing marker $flag"}
}
foreach ($flag in 'CHAIRS','CREATED','REMOTE','RECOVER','LOCATION','MISSING','DIMENSION','UNLOADED','REPLACED') {
    if ($log -notmatch "HARBOR_$flag\b") {throw "Missing marker $flag"}
}
foreach ($flag in 'RESERVED','RELEASE','RIDE','BUTTONAUTH','BARBUY','BARDRAW','BARREAD','BARPICK','BARSKIP','CLEARVIEW') {
    if ($log -notmatch "HARBOR_$flag\b") {throw "Missing marker $flag"}
}
foreach ($flag in 'SKIN','RESKIN','GOLD','RICH','EMPTY','LOCAL','LOCALSTART','WAITING') {
    if ($log -notmatch "HARBOR_$flag\b") {throw "Missing marker $flag"}
}
foreach ($flag in 'PLAQUES','LAP','LASTLOT','LIGHTHOUSE','DOCK','FESTIVAL') {
    if ($log -notmatch "HARBOR_$flag\b") {throw "Missing marker $flag"}
}
foreach ($flag in 'MIGRATED','BOT','SEATED','MATCH','BOTFULL','UNIQUE','BOTLESS','BOTROLL','BOTORDER','BOTBUY','BOTDRAW','BOTPICK','BOTSKIP','HUMAN','SIGHT','FARPANEL','BOTCLEAR') {
    if ($log -notmatch "HARBOR_$flag\b") {throw "Missing marker $flag"}
}
if ($log -notmatch 'HARBOR_ESTATES\b' -or $log -notmatch 'HARBOR_DOWNGRADE\b') {throw 'Missing estate model checks'}
if ($log -notmatch 'HARBOR_LIGHTING\b') {throw 'Missing lighting and chair migration'}
if ($log -match '/ERROR|execution stopped due to limit|Failed to decode value') {throw 'Server errors'}
Select-String logs/latest.log -Pattern 'HARBOR_'
