"""Download and cache CC0 Poly Haven HDRIs, PBR textures, and 3D models for Empire Studios."""
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\assets")
HEADERS = {"User-Agent": "EmpireStudioBlender/2.0"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def download(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        print(f"  [cached] {dest.name}")
        return True
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        while True:
            chunk = r.read(65536)
            if not chunk:
                break
            f.write(chunk)
    print(f"  [saved]  {dest} ({dest.stat().st_size // 1024} KB)")
    return True


def download_hdri(asset_id: str, res: str = "2k"):
    print(f"[HDRI] {asset_id} ({res})")
    data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    hdri = data.get("hdri", {}).get(res, {})
    fmt = "exr" if "exr" in hdri else "hdr"
    url = hdri[fmt]["url"]
    download(url, ROOT / "hdris" / f"{asset_id}_{res}.{fmt}")


def download_texture(asset_id: str, res: str = "2k"):
    print(f"[TEX] {asset_id} ({res})")
    data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    out_dir = ROOT / "textures" / asset_id
    for map_key in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement"):
        m = data.get(map_key, {}).get(res, {})
        if not m:
            continue
        fmt = "jpg" if "jpg" in m else ("png" if "png" in m else next(iter(m.keys())))
        url = m[fmt]["url"]
        download(url, out_dir / f"{asset_id}_{map_key.lower()}_{res}.{fmt}")


def download_model(asset_id: str, subdir: str, res: str = "2k"):
    print(f"[MODEL] {asset_id} -> {subdir} ({res})")
    data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    out_dir = ROOT / subdir / asset_id
    gltf_res = data.get("gltf", {}).get(res, {}).get("gltf")
    if not gltf_res:
        # fallback to 1k
        gltf_res = data.get("gltf", {}).get("1k", {}).get("gltf")
    if not gltf_res:
        print(f"  [warn] No gltf found for {asset_id}")
        return
    download(gltf_res["url"], out_dir / f"{asset_id}.gltf")
    for rel_path, info in gltf_res.get("include", {}).items():
        download(info["url"], out_dir / rel_path)


if __name__ == "__main__":
    hdris = ["autumn_meadow", "kiara_interior", "hausdorf_meadow"]
    textures = ["concrete_floor_02", "leafy_grass", "oak_wood_planks", "beige_wall_001"]
    foliage = ["jacaranda_tree", "grass_medium_01", "grass_medium_02", "fern_02", "tree_stump_01", "shrub_01"]
    props = ["wooden_crate_01", "dry_branches_medium_01", "potted_plant_01"]

    for h in hdris:
        try:
            download_hdri(h, "2k")
        except Exception as e:
            print("  ERR:", e)
    for t in textures:
        try:
            download_texture(t, "2k")
        except Exception as e:
            print("  ERR:", e)
    for m in foliage:
        try:
            download_model(m, "foliage", "2k")
        except Exception as e:
            print("  ERR:", e)
    for m in props:
        try:
            download_model(m, "props", "2k")
        except Exception as e:
            print("  ERR:", e)
    print("DONE!")
