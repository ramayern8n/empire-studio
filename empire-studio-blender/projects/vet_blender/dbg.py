import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(sys.argv[sys.argv.index("--")+1]))
seen=0
for m in bpy.data.materials:
    if not m.use_nodes: continue
    p=[n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"]
    if not p: print(m.name,"no principled",[n.type for n in m.node_tree.nodes]); continue
    p=p[0]
    print(m.name, "base",tuple(round(x,2) for x in p.inputs["Base Color"].default_value), "linked",p.inputs["Base Color"].is_linked, "metal",round(p.inputs["Metallic"].default_value,2),"rough",round(p.inputs["Roughness"].default_value,2),"alpha",round(p.inputs["Alpha"].default_value,2), "nodes",[n.type for n in m.node_tree.nodes][:6])
    seen+=1
    if seen>14: break
print("meshes",len([o for o in bpy.data.objects if o.type=="MESH"]))
