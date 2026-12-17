# Renders the 320 3D frames in 4 resumable segments (Cycles OptiX 1080x1920). Do NOT run while other Blender renders use the GPU.
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$script = "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\animate_bath_flood.py"
foreach ($seg in @(@(1,80), @(81,160), @(161,240), @(241,320))) {
    & $blender --background --python $script -- --mode render --start $seg[0] --end $seg[1]
}
