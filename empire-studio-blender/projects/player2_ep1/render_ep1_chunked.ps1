param(
    [ValidateSet("all", "half1", "half2", "open", "b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9")]
    [string]$Only = "all",
    [int]$Samples = 20,
    [int]$ChunkSize = 500
)

$ErrorActionPreference = "Stop"
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$py = "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"
$dir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1"

$jobs = @(
    @{ Id = "open"; Half = "half1"; Script = "ep1_open_v3_cinema25.py";     Total = 1200; MuxTag = "00_open_v3"; FramesDir = "open_v3_frames" },
    @{ Id = "b1";   Half = "half1"; Script = "ep1_block01_rope_boy.py";     Total = 2547; MuxTag = "01_block1";  FramesDir = "b1_frames" },
    @{ Id = "b2";   Half = "half1"; Script = "ep1_block02_the_exploit.py";  Total = 2869; MuxTag = "02_block2";  FramesDir = "b2_frames" },
    @{ Id = "b3";   Half = "half1"; Script = "ep1_block03_thirty_three.py"; Total = 1559; MuxTag = "03_block3";  FramesDir = "b3_frames" },
    @{ Id = "b4";   Half = "half1"; Script = "ep1_block04_fine_print.py";   Total = 1727; MuxTag = "04_block4";  FramesDir = "b4_frames" },
    @{ Id = "b5";   Half = "half2"; Script = "ep1_block05_payback.py";      Total = 1423; MuxTag = "05_block5";  FramesDir = "b5_frames" },
    @{ Id = "b6";   Half = "half2"; Script = "ep1_block06_same_quest.py";   Total = 2700; MuxTag = "06_block6";  FramesDir = "b6_frames" },
    @{ Id = "b7";   Half = "half2"; Script = "ep1_block07_zero_percent.py"; Total = 1177; MuxTag = "07_block7";  FramesDir = "b7_frames" },
    @{ Id = "b8";   Half = "half2"; Script = "ep1_block08_divide_by_zero.py"; Total = 2747; MuxTag = "08_block8"; FramesDir = "b8_frames" },
    @{ Id = "b9";   Half = "half2"; Script = "ep1_block09_player_zero.py";  Total = 2030; MuxTag = "09_block9";  FramesDir = "b9_frames" }
)

foreach ($j in $jobs) {
    $match = ($Only -eq "all") -or ($Only -eq $j.Id) -or ($Only -eq $j.Half)
    if (-not $match) { continue }

    $fdir = Join-Path $dir $j.FramesDir
    if (-not (Test-Path $fdir)) { New-Item -ItemType Directory -Path $fdir | Out-Null }

    Write-Host "`n================ RENDER $($j.Id.ToUpper()) (1..$($j.Total), EEVEE $Samples spp) ================"
    for ($s = 1; $s -le $j.Total; $s += $ChunkSize) {
        $e = [math]::Min($j.Total, $s + $ChunkSize - 1)
        $missing = 0
        for ($fr = $s; $fr -le $e; $fr++) {
            $fp = Join-Path $fdir ("frame_{0:D4}.png" -f $fr)
            if (-not (Test-Path $fp) -or (Get-Item $fp).Length -le 10000) {
                $missing++
                break
            }
        }
        if ($missing -eq 0) {
            Write-Host "[$($j.Id)] chunk $s..$e already complete - skipping."
            continue
        }
        $t0 = Get-Date
        Write-Host "[$($j.Id)] rendering chunk $s..$e ..."
        & $bl --background --python (Join-Path $dir $j.Script) -- --mode render --engine EEVEE --samples $Samples --start $s --end $e
        if ($LASTEXITCODE -ne 0) {
            throw "Blender failed on $($j.Id) chunk $s..$e (exit $LASTEXITCODE)"
        }
        $dt = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)
        Write-Host "[$($j.Id)] chunk $s..$e finished in ${dt}s"
    }

    Write-Host "[$($j.Id)] muxing segment $($j.MuxTag)..."
    & $py (Join-Path $dir "assemble_ep1_full.py") --mux-one $j.MuxTag
    if ($LASTEXITCODE -ne 0) {
        throw "Mux failed on $($j.Id)"
    }
}

if ($Only -in @("all", "half1", "half2")) {
    Write-Host "`n================ ASSEMBLING EP1 MASTER ($Only) & QC ================"
    & $py (Join-Path $dir "assemble_ep1_full.py") --scope $Only
    if ($LASTEXITCODE -ne 0) { throw "Master assembly failed" }
    Write-Host "[EP1_${Only}_COMPLETE] Ready for review!"
}
