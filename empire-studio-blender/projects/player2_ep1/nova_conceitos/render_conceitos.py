"""Imagens-conceito (SÓ stills, CPU, não toca a GPU ocupada) das melhorias propostas para o Ep.1.
Uso: blender -b --factory-startup -P render_conceitos.py -- --scene hall_deer [--w 1280 --samples 48]
Não altera nenhum arquivo original: só escreve em nova_conceitos/out/."""
import sys, argparse, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
sys.path.insert(0, str(R/'scripts')); sys.path.insert(0, str(R/'projects/player2_ep1'))
import bpy
from mathutils import Vector
import empire_director as ed, canonical_cast as cc, p2_cinema25 as p2, roblox_library as rl
import ep1_block01_rope_boy as b1
import ep1_block08_divide_by_zero as b8

ap = argparse.ArgumentParser()
ap.add_argument('--scene', required=True); ap.add_argument('--w', type=int, default=1280)
ap.add_argument('--samples', type=int, default=48); ap.add_argument('--tag', default='')
ap.add_argument('--device', default='GPU', choices=('GPU','CPU'))
a = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
OUT = HERE/'out'; OUT.mkdir(exist_ok=True)

def cpu_render(w):
    p2.setup_eevee_or_cycles(engine='CYCLES', width=w, height=w*9//16, samples=a.samples, exposure=0.14, motion_blur=False)
    sc = bpy.context.scene
    if a.device == 'CPU':
        sc.cycles.device = 'CPU'
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4; sc.cycles.sample_clamp_indirect = 3.0

def shot(name, cam_pos, target, lens=32, fstop=2.8, h=None):
    p2.set_cam(h['cam'], cam_pos, target, lens, fstop)
    bpy.context.scene.camera = h['cam']
    bpy.context.scene.render.filepath = str(OUT/f'{name}{a.tag}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name, flush=True)

if a.scene == 'hall_deer':
    h = b1.setup_school_scene(); b1.apply_school_frame(h, 60)
    cpu_render(a.w)
    col = h['col']
    deer = rl.load_roblox_creature('deer_99nights', col, location=(4.9, 1.3, 0.0), rot_z_deg=-62, target_height=2.2)
    ed.add_area_light('DeerRim', (3.2, -0.8, 2.8), (4.9, 1.3, 1.2), energy=260, size=1.6, color=(1.0, 0.25, 0.22))
    # 1) plano do gancho: câmera do B1 (Kyle/Brian em primeiro plano, Cervo ao fundo desfocado)
    shot('hall_deer_A_b1_cam', (-4.9, -1.65, 1.12), (-2.0, 1.6, 1.25), 32, 3.0, h)
    # 2) plano revelação: sobre o ombro do Brian, foco no Cervo
    shot('hall_deer_B_reveal', (-3.9, 0.55, 1.30), (4.9, 1.3, 1.35), 46, 2.4, h)
elif a.scene == 'cafe_cameos':
    h = b1.setup_school_scene(); b1.apply_school_frame(h, 720)
    cpu_render(a.w)
    col = h['col']
    speed = cc.load_canonical_character('viral_speed', expression='speedSiuuu', location=(-6.2, -12.0, 0.0))
    caseoh = cc.load_canonical_character('viral_caseoh', expression='bigHappy', location=(1.6, -14.8, 0.0))
    noob = cc.load_canonical_character('viral_noob', expression='surprised', location=(2.9, -11.4, 0.0))
    for ch, yaw in ((speed, 40), (caseoh, 200), (noob, 250)):
        ch['world'].rotation_euler.z = math.radians(yaw)
    shot('cafe_cameos_A', (-0.5, -9.0, 1.55), (-2.0, -13.4, 1.05), 28, 3.2, h)
elif a.scene == 'gym_cameos':
    import sculta_props as sp
    h = b8.setup_scene(); b8.apply_frame(h, 70)
    cpu_render(a.w)
    col = bpy.context.scene.collection
    for name, expr, y, yaw in (('josh', 'bigHappy', 2.40, -92), ('viral_speed', 'speedCrazyGrin', -1.97, -100), ('viral_mrbeast', 'cocky', 3.95, -90)):
        c = cc.load_canonical_character(name, expr, (9.16, y, 0.76), yaw)
        p2.pose_seated(c, 4, False)
        cc.pose_joint(c, 'shoulder_L', (-25, -13, 0)); cc.pose_joint(c, 'shoulder_R', (-26, 13, 0))
    shot('gym_cameos_A', (3.4, -1.2, 1.55), (9.2, 1.4, 1.15), 34, 3.2, h)
else:
    raise SystemExit('cena desconhecida')
print('[CONCEITO_OK]')
