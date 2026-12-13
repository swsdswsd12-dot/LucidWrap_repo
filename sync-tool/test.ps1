$ErrorActionPreference = 'Stop'
$exe = Join-Path (Split-Path $PSScriptRoot -Parent) 'LucidWrapSync.exe'
$fixture = Join-Path ([System.IO.Path]::GetTempPath()) ('LucidWrapSync-test-' + [guid]::NewGuid().ToString('N'))
$remote = Join-Path $fixture 'remote.git'
$shop = Join-Path $fixture '매장 work'
$homeFixture = Join-Path $fixture '집 work'
New-Item -ItemType Directory -Path $fixture | Out-Null
function Invoke-TestGit([string]$folder, [string[]]$arguments) {
    $result = & git -C $folder @arguments 2>&1
    if ($LASTEXITCODE -ne 0) { throw ($result -join "`n") }
    return ($result -join "`n")
}
function Invoke-SyncFixture([string]$folder, [string]$operation, [int]$expected = 0) {
    $taskProcess = Start-Process -FilePath $exe -ArgumentList @('--test', ('"' + $folder + '"'), $operation) -PassThru -WindowStyle Hidden
    $taskProcess.WaitForExit()
    if ($taskProcess.ExitCode -ne $expected) { throw "Sync $operation exit=$($taskProcess.ExitCode), expected=$expected. See $env:TEMP\LucidWrapSync-test.log" }
}
Invoke-TestGit $fixture @('init','--bare','--initial-branch=main',$remote) | Out-Null
Invoke-TestGit $fixture @('clone',$remote,$shop) | Out-Null
Invoke-TestGit $shop @('config','user.name','Sync Test') | Out-Null
Invoke-TestGit $shop @('config','user.email','sync-test@example.invalid') | Out-Null
Invoke-TestGit $shop @('lfs','install','--local') | Out-Null
Set-Content -LiteralPath (Join-Path $shop '.sync-test-fixture') -Value 'isolated fixture'
Set-Content -LiteralPath (Join-Path $shop '.gitattributes') -Value '*.bin filter=lfs diff=lfs merge=lfs -text' -Encoding ascii
Set-Content -LiteralPath (Join-Path $shop '.gitignore') -Value '*.ignored' -Encoding ascii
Set-Content -LiteralPath (Join-Path $shop 'tracked.txt') -Value 'shop initial' -Encoding utf8
[System.IO.File]::WriteAllBytes((Join-Path $shop 'sample.bin'), [byte[]](0..255))
Invoke-SyncFixture $shop 'push'
$message = Invoke-TestGit $shop @('log','-1','--format=%s')
if ($message -notmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$') { throw "Timestamp format incorrect: $message" }
Invoke-TestGit $fixture @('clone',$remote,$homeFixture) | Out-Null
Invoke-TestGit $homeFixture @('config','user.name','Sync Test') | Out-Null
Invoke-TestGit $homeFixture @('config','user.email','sync-test@example.invalid') | Out-Null
Set-Content -LiteralPath (Join-Path $homeFixture 'remote-only.txt') -Value 'divergent remote' -Encoding utf8
Invoke-TestGit $homeFixture @('add','--all') | Out-Null
Invoke-TestGit $homeFixture @('commit','-m','remote divergence') | Out-Null
Invoke-TestGit $homeFixture @('push','origin','main') | Out-Null
Set-Content -LiteralPath (Join-Path $shop 'tracked.txt') -Value 'shop wins' -Encoding utf8
Invoke-SyncFixture $shop 'push'
$shopHead = Invoke-TestGit $shop @('rev-parse','HEAD')
$remoteHead = Invoke-TestGit $remote @('rev-parse','main')
if ($shopHead -ne $remoteHead) { throw 'Force push did not update remote' }
Set-Content -LiteralPath (Join-Path $homeFixture 'tracked.txt') -Value 'unsaved home work' -Encoding utf8
Set-Content -LiteralPath (Join-Path $homeFixture 'untracked.txt') -Value 'must be removed' -Encoding utf8
Set-Content -LiteralPath (Join-Path $homeFixture 'cache.ignored') -Value 'must be removed' -Encoding utf8
[System.IO.File]::WriteAllBytes((Join-Path $homeFixture 'sample.bin'), [byte[]](1,2,3))
Invoke-SyncFixture $homeFixture 'pull'
if ((Invoke-TestGit $homeFixture @('rev-parse','HEAD')) -ne $shopHead) { throw 'Pull HEAD mismatch' }
foreach ($name in @('remote-only.txt','untracked.txt','cache.ignored')) {
    if (Test-Path -LiteralPath (Join-Path $homeFixture $name)) { throw "Pull did not remove $name" }
}
if ((Get-FileHash -LiteralPath (Join-Path $shop 'sample.bin')).Hash -ne (Get-FileHash -LiteralPath (Join-Path $homeFixture 'sample.bin')).Hash) { throw 'LFS restoration mismatch' }
if ((Get-Content -LiteralPath (Join-Path $homeFixture 'tracked.txt') -Raw).Trim() -ne 'shop wins') { throw 'Tracked contents mismatch' }
# An unavailable remote must fail before overwriting local work.
Invoke-TestGit $homeFixture @('remote','set-url','origin',(Join-Path $fixture 'missing.git')) | Out-Null
Set-Content -LiteralPath (Join-Path $homeFixture 'tracked.txt') -Value 'preserve after failure' -Encoding utf8
Invoke-SyncFixture $homeFixture 'pull' 1
if ((Get-Content -LiteralPath (Join-Path $homeFixture 'tracked.txt') -Raw).Trim() -ne 'preserve after failure') { throw 'Failed pull changed local work' }
[pscustomobject]@{Result='PASS';Timestamp=$message;ForcePush=$true;OverwritePull=$true;LfsContentVerified=$true;FailurePreservesLocal=$true;Fixture=$fixture} | ConvertTo-Json
