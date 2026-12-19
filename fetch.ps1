param([Parameter(Mandatory)][string]$Root, [switch]$Licensed)
$ErrorActionPreference='Stop'
if (!$Licensed) { throw 'Registered, eligible participants only. Read the official license before passing -Licensed.' }
$base=[IO.Path]::GetFullPath($Root)
if ($base.StartsWith($PSScriptRoot,[StringComparison]::OrdinalIgnoreCase)) {throw 'Use a separate directory outside this repository.'}
$rev='af2355877299e99b27e247951415e6fb5a40fc82'
function Save-GridInput([string]$Name) {
    $file=Join-Path $base $Name
    if (Test-Path -LiteralPath $file) {return}
    curl.exe -fsSL --max-time 140 --retry 3 "https://raw.githubusercontent.com/cloud9esports/stl-hackathon-2026-grid-starter/$rev/$Name" -o "$file.part"
    if ($LASTEXITCODE -ne 0) {throw 'Download failed'}
    Rename-Item -LiteralPath "$file.part" -NewName ([IO.Path]::GetFileName($file))
}
New-Item -ItemType Directory -Force -Path $base,"$base\val","$base\meta","$base\val-ability-supplements" | Out-Null
if ((Test-Path "$base\revision.txt") -and ((Get-Content "$base\revision.txt") -ne $rev)) {throw 'Use clean directory'}
Set-Content "$base\revision.txt" $rev -Encoding ascii
foreach ($name in 'LICENSE.md','AGENTS.md','README.md','val/series.csv','meta/games.csv','meta/rosters.csv','val-ability-supplements/README.md'){Save-GridInput $name}
$games=Import-Csv "$base\meta\games.csv" | Where-Object { $_.title -eq 'val' -and $_.session_valid -eq 'True' -and $_.finished -eq 'True' -and $_.map -eq 'lotus' -and 'Cloud9 GC' -in @($_.team1_name,$_.team2_name) }
$ids=Import-Csv "$base\meta\rosters.csv" | Where-Object { $_.title -eq 'val' -and $_.game_id -in $games.game_id -and $_.team_name -eq 'Cloud9 GC' -and $_.participation_status -eq 'active' } | Group-Object game_id | Where-Object { ($_.Group.character_name | Sort-Object) -join '/' -eq 'fade/neon/omen/viper/vyse' } | ForEach-Object { $_.Group[0].series_id }
$index=Import-Csv "$base\val\series.csv"
$series=$index | Where-Object {
    $circuit = ($_.event -split ' - ',2)[0]
    ($_.series_id -in $ids -and $circuit -ceq 'Game Changers NA') -or
    $circuit -ceq 'VCT Americas' -or $_.event -ceq 'VALORANT Masters - Masters Toronto'
} | Sort-Object scheduled_start
Write-Output "Selected series $($series.Count)"
foreach ($row in $series) {
    if ($row.series_id -notmatch '^\d+$' -or $row.file -ne "val/events_$($row.series_id)_grid.jsonl.zst" -or $row.ability_supplement -ne "val-ability-supplements/$($row.series_id).jsonl.zst") {throw 'Invalid index paths'}
    Save-GridInput $row.ability_supplement
    Save-GridInput $row.file
    Write-Output 'Pair ready'
}
