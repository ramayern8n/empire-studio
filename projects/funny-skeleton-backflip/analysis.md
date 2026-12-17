# Clip Analysis — `funny-skeleton-backflip`

- **Source file:** `projects/funny-skeleton-backflip/source_clip.webm` (`1080x1920`, 30 fps, `15.30 s` total; real viral clip `0.00–4.95 s`, competitor Roblox reference `5.00–15.30 s`).
- **One-sentence premise:** A guy at an airport terminal plays with an interactive X-ray skeleton kiosk and does two backflips while the on-screen skeleton mirrors him — in our Roblox version, Brian does an even cleaner backflip, celebrates smugly, and his own skeleton steps OUT of the screen, steals his suitcase, leaves Brian collapsed boneless on the carpet, and boards Gate B7 in his place.

## Real-clip moments (`0.00–4.95 s`, sound levels measured via RMS)
| Time | Action | Camera | Sound level |
|---|---|---|---|
| `0.00–1.50 s` | Man stands in front of red airport X-ray kiosk, lifts leg & waves; blue skeleton mirrors him | Static rear-3/4 wide | `-19` to `-14.5 dB` (upbeat meme track) |
| `1.50–3.00 s` | Man crouches and executes 1st backflip; screen skeleton flips with him | Static wide | `-16` to `-13.9 dB` |
| `3.00–4.95 s` | Man steps back, launches into 2nd high backflip and lands cleanly | Static wide | `-21` to `-13.8 dB` |
| `5.00 s` | Exact cut point (frame diff = 70.0) into competitor's Roblox clip — we cut cleanly at `4.93 s` (`4.93 s` duration) so 0 competitor frames leak in | — | — |

## Registry check (all searched via `scripts/registry.ts search`)
- `airport` → NEW: build Empire Cinema set `airportTerminal` (`src/engine/sets/airportTerminal.ts`) + reusable `makeAirportCarpetPbr` (`src/engine/tex/pbr.ts`).
- `skeleton` → NEW: build articulated 3D VFX `skeletonKiosk` + `cartoonSkeleton` (`src/engine/vfx/airport.ts`).
- `suitcase` → NEW: build Empire purple/gold rolling hardshell VFX `rollingSuitcase` (`src/engine/vfx/airport.ts`).
- Characters: reuse canonical `brian` and `maya` (dressed in Airport Gate Agent look or crisp `guard`/custom `gateAgent` in project cast so Brian & Maya stay recognizable — let's use a crisp uniformed `gateAgent` with friendly face!).
- Looks: use mandatory Empire Cinema `CINEMA_INDOOR` (`AgX` + `studioSoft` PMREM + 3-point lighting + GTAO + `cinemaAvatar: true`).
