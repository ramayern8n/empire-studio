import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--")+1])
root=next(o for o in bpy.data.objects if o.name.startswith("GLB:prop_hatch_car_red"))
def show(o,d=0):
    if d>4: return
    print("  "*d, o.name, o.type, tuple(round(x,3) for x in o.scale), tuple(round(x,2) for x in o.location), "kids",len(o.children))
    for c in o.children[:3]: show(c,d+1)
show(root)
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith("prop") : pass
