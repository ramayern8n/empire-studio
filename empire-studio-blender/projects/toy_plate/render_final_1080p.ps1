# Renders the 356 3D frames in 4 resumable segments (Cycles OptiX 1080x1920). Do NOT run while other Blender renders use the GPU.
# FIRST run `--mode board` and approve the board sheet.
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$script = "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\toy_plate\animate_toy_plate.py"
foreach ($seg in @(@(1,90), @(91,180), @(181,270), @(271,356))) {
    & $blender --background --python $script -- --mode render --start $seg[0] --end $seg[1]
}
