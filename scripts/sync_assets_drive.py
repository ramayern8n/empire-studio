"""Empire Studios — Secondary 5 TB Google Drive Asset Backup & Multi-PC Sync Utility.
Safely mirrors ALL reusable production assets (characters, 146 Roblox Studio GLBs & raw exports,
Sculta pets/props, Poly Haven PBR textures & HDRIs, Blender sets/scenarios, scripts & docs)
to your PERSONAL 5 TB Google Drive account — strictly ISOLATED from the Studio Final Videos Drive (G:\\)!

Usage:
  1. Connect your 5 TB Google account in Google Drive for Desktop:
     Taskbar Google Drive icon -> Profile picture -> 'Add another account' -> mounts automatically as H:\\ (or next free letter)!
  2. Run a dry-run preview first:
     python empire-studio/scripts/sync_assets_drive.py --dry-run
  3. Run real incremental sync (only copies new/changed files!):
     python empire-studio/scripts/sync_assets_drive.py
     # Or specify an explicit target folder:
     python empire-studio/scripts/sync_assets_drive.py --dest "H:\\Meu Drive\\Empire Studio Assets"
"""
import argparse
import os
import string
import subprocess
import sys
from pathlib import Path

WORKSPACE_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos")
FINAL_VIDEOS_DRIVE = "G:"  # HARD-PROTECTED: NEVER write raw assets/projects to Final Videos Drive!

# Reusable studio folders mirrored to your 5 TB Drive (excludes heavy temporary frame renders & node_modules!)
SYNC_TARGETS = [
    ("empire-studio-blender/cast", "empire-studio-blender/cast"),
    ("empire-studio-blender/assets", "empire-studio-blender/assets"),
    ("empire-studio-blender/sets", "empire-studio-blender/sets"),
    ("empire-studio-blender/scripts", "empire-studio-blender/scripts"),
    ("empire-studio-blender/docs", "empire-studio-blender/docs"),
    ("empire-studio/data", "empire-studio/data"),
    ("empire-studio/scripts", "empire-studio/scripts"),
    ("empire-studio/docs", "empire-studio/docs"),
    ("empire-studio-blender/projects", "empire-studio-blender/projects"),
]

# Skip giant throwaway render caches / mp4 previews / pycache so sync is fast and clean across PCs!
EXCLUDE_DIRS = ["__pycache__", "renders", "frames", "tmp", "node_modules", ".git"]
EXCLUDE_FILES = ["*.blend1", "*.blend2", "*.tmp", "*.log", "*.mp4"]


def detect_secondary_google_drive() -> Path | None:
    """Find a mounted secondary Google Drive letter (H:, I:, D:, E:, etc.) while strictly skipping C: and G:."""
    for letter in string.ascii_uppercase:
        if letter in ("C", "G"):
            continue
        root = Path(f"{letter}:\\")
        if not root.exists():
            continue
        for sub in ("Meu Drive", "My Drive"):
            cand = root / sub
            if cand.exists():
                return cand / "Empire Studio Assets"
    return None


def sync_folder(src: Path, dst: Path, dry_run: bool = False) -> tuple[int, str]:
    if not src.exists():
        return 0, f"[skip] missing source: {src}"
    cmd = [
        "robocopy",
        str(src),
        str(dst),
        "/E",          # include subdirectories
        "/XO",         # exclude older files (fast incremental sync!)
        "/R:2",        # 2 retries max
        "/W:2",        # 2s wait
        "/NP",         # no noisy progress bars
        "/NFL",        # concise output
        "/NDL",
        "/XD", *EXCLUDE_DIRS,
        "/XF", *EXCLUDE_FILES,
    ]
    if dry_run:
        cmd.append("/L")  # list-only dry run!
    res = subprocess.run(cmd, capture_output=True, text=True)
    # Robocopy exit codes 0..7 are SUCCESS (0=no change, 1=copied, 2=extras, 3=both, etc.)
    ok = res.returncode < 8
    status = "DRY-RUN OK" if dry_run else ("SYNCED" if ok else f"ERROR (code {res.returncode})")
    return (0 if ok else res.returncode), f"[{status}] {src.relative_to(WORKSPACE_ROOT)} -> {dst}"


def main():
    ap = argparse.ArgumentParser(description="Sync Empire Studio reusable assets & sets to secondary 5 TB Google Drive.")
    ap.add_argument("--dest", type=str, default="", help="Destination root on secondary Drive (e.g. 'H:\\Meu Drive\\Empire Studio Assets')")
    ap.add_argument("--dry-run", action="store_true", help="Preview what would sync without copying files")
    args = ap.parse_args()

    if args.dest:
        dest_root = Path(args.dest)
    else:
        dest_root = detect_secondary_google_drive()
        if dest_root is None:
            print("==========================================================================")
            print("NAO ENCONTREI O SEGUNDO GOOGLE DRIVE (5 TB) MONTADO AINDA NESTE PC!")
            print("--------------------------------------------------------------------------")
            print("Como conectar em 30 segundos (sem mexer no Drive G:\\ de videos finais):")
            print("  1. Clique no icone do Google Drive perto do relogio do Windows.")
            print("  2. Clique na foto de perfil (canto superior direito) -> 'Adicionar outra conta'.")
            print("  3. Faca login na sua conta de 5 TB -> o Windows monta automaticamente como H:\\!")
            print("  4. Rode novamente: python empire-studio/scripts/sync_assets_drive.py")
            print("==========================================================================")
            sys.exit(2)

    # HARD SAFETY GUARD: NEVER allow syncing into G:\ (Final Videos Studio Drive!)
    if str(dest_root).upper().startswith(FINAL_VIDEOS_DRIVE):
        print(f"BLOQUEADO POR SEGURANCA: '{dest_root}' fica no Drive G:\\ (exclusivo para videos finais!).")
        print("Use a letra do seu segundo Drive de 5 TB (ex.: H:\\Meu Drive\\Empire Studio Assets).")
        sys.exit(1)

    print(f"=== Empire Studio 5 TB Drive Sync ({'DRY-RUN' if args.dry_run else 'LIVE'}) ===")
    print(f"Destino seguro: {dest_root}")
    failures = 0
    for rel_src, rel_dst in SYNC_TARGETS:
        src = WORKSPACE_ROOT / rel_src
        dst = dest_root / rel_dst
        code, msg = sync_folder(src, dst, dry_run=args.dry_run)
        print(" ", msg)
        if code != 0:
            failures += 1

    print("=== CONCLUIDO ===" if failures == 0 else f"=== CONCLUIDO COM {failures} AVISOS ===")
    sys.exit(0 if failures == 0 else 1)


if __name__ == "__main__":
    main()
