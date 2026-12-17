# Sound library: what each sound is for

Read this before placing sounds. The first table is the user's own pack with the user's own instructions; follow them.
The second table is the public-domain set fetched for the story world (rain, fire, crowds). Use both: the pack gives the
edit its punctuation (pops, whooshes, risers), the second gives the world its sound.

## The user's pack (their labels)
| Sound | Length | What it is | Where to use it |
|---|---|---|---|
| `whoosh_air` | 0.97 s | whoosh (the click at the end removed) | camera whips and fast moves |
| `bell_pop` | 0.86 s | pop in / pop out with a bell-like ring | something popping in or out of the picture |
| `loading_soft` | 1.03 s | soft loading sound | when something is loading, filling or getting ready |
| `pop_soft_in` | 0.17 s | soft pop-in | a gentle appearance; a good default pop |
| `camera_shutter` | 0.64 s | camera shutter | a snapshot, a freeze, a reveal held like a photo |
| `riser` | 1.84 s | riser | building up to a cut or a reveal |
| `riser_fear` | 7.15 s | fear riser (long) | dread building: the threat approaches, before the disaster |
| `whoosh_quick` | 0.23 s | soft quick whoosh | small fast moves: a gesture, a quick pan, an object passing |
| `clock_tick` | 2.98 s | ticking clock | time passing, waiting, a countdown |
| `pop_soft` | 0.12 s | soft pop | small appearances and face changes |
| `loading_anim` | 3.81 s | soft loading for animation | under something being built, drawn or assembled on screen |
| `money` | 0.83 s | money sound | money, prices, treasure, a reward |
| `pop_b` | 0.76 s | pop | appearances; alternate with the other pops |
| `click` | 0.19 s | click | a switch, a decision, a small precise action |
| `whoosh_short` | 0.15 s | whoosh | camera whips and fast cuts; alternate with whoosh_air |
| `riser_burst` | 2.31 s | soft riser that starts slow and then bursts | a build that ends in an impact or a big reveal |
| `pop_c` | 0.23 s | pop | appearances; alternate with the other pops |
| `transition` | 0.77 s | transition sound | transitions and cuts to a new place or time |

How to place them:
- **Pops and clicks** go on the frame something appears, changes or is pointed at. Vary them: do not use the same pop twice in a row.
- **Whooshes** go on camera whips and fast moves, starting on the first frame of the move.
- **Risers must END on the cut or the reveal.** Give the sound a `lead` equal to its length (in seconds) so it starts early and peaks on the frame you name.
- **`transition`** goes on a hard change of place or time, on the first frame of the new shot.
- **`clock_tick`, `loading_soft`, `loading_anim`** run under waiting, counting or building moments; keep them a few dB down (`gain` -4).
- Keep the rain, fire and crowd layers as they are; these sounds are added on top, never instead.

## The story-world set
| Sound | Length | Kind | Source title |
|---|---|---|---|
| `pop` | 0.5 s | single event | cartoon poppyup appearances -0003.aiff |
| `drip` | 0.47 s | single event | Water_drop_9.wav |
| `thunder` | 4.0 s | single event | Thunder Clap |
| `splash` | 2.0 s | single event | Water splash, emptying a bucket 1 |
| `rain_light` | 30.0 s | background layer (give it `dur`) | Light rain falling at night in Hawaii |
| `rain_heavy` | 30.0 s | background layer (give it `dur`) | Heavy rain_clear recording |
| `fire` | 30.0 s | background layer (give it `dur`) | fire crackles |
| `crowd_panic` | 11.73 s | background layer (give it `dur`) | Crowd Screaming |
| `crowd_cheer` | 5.13 s | background layer (give it `dur`) | Short Crowd Cheer 2.flac |
| `hiss` | 3.0 s | single event | Steam.wav |

## Added with "mountain-lullaby" (2026-12-04)
| Sound | Length | Kind | What it is |
|---|---|---|---|
| `frog_croak` | 0.5 s | single event | one frog |
| `croak_deep` | 1.0 s | single event | a huge, slow croak (made from frog_croak) |
| `frog_chorus` | 24.0 s | background layer (give it `dur`) | many frogs |
| `rumble` | 14.0 s | background layer (give it `dur`) | the ground or a mountain shaking |
| `explosion` | 3.5 s | single event | a distant eruption or blast |
| `rockslide` | 3.8 s | single event | stones falling |
| `dog_bark` | 0.4 s | single event | a dog |
| `glass_rattle` | 2.2 s | single event | windows shaking |
| `snore` | 3.0 s | single event | snoring |
| `door_creak` | 1.0 s | single event | a door |

`fire`, `crowd_panic`, `crowd_cheer` and `hiss` are in the folder too. `pop`, `drip`, `thunder`, `splash`, `rain_light` and `rain_heavy` are listed
above but their files are not in the library: fetch them (after the user agrees to the download) before using them.
Check that every file named in this guide exists.

## Generated with ElevenLabs (funny-icecream-river, 12/12/2026), model eleven_text_to_sound_v2
| name | length | prompt used |
|---|---|---|
| `gen_splash_dive` | 2.0 s | A person jumps into a river: one big cartoon water splash, then heavy droplets falling back into the water |
| `gen_lick` | 2.0 s | Close-up cartoon foley: a tongue happily licking soft-serve ice cream, two wet slurps |
| `gen_fish_blub` | - | A single comedic fish blub: one round wet underwater bubble mouth pop, dry and close |
| `gen_shock_sting` | 3.0 s | Comedic shock sting: record scratch followed by one deep dramatic orchestral hit |
| `gen_river_city` | 6.0 s, bed | Calm city riverside ambience: gentle water lapping, distant traffic, a few small birds, no voices |
| `gen_child_giggle` | - | A mischievous child giggle, short "hee-hee-hee", close and dry |
| `gen_kitten_meow` | - | A tiny kitten gives one short, cute, curious meow, close and dry, cartoon style |
| `gen_sushi_munch` | - | Close-up cartoon foley: a mouth happily chewing sushi, four wet juicy munching bites, then a swallow, no voice |
| `voz/brian_mmm-aaah-hot` | - | Brian (Geno, eleven_v4): "Mmmm! [screaming] AAAH! HOT!" |
| `voz/kyle_huh-haha` | - | Kyle (Charlie, eleven_v4): "Huh? [laughing] HA HA HA!" |

## funny-grasshopper (2026-12-12, ElevenLabs, 33 credits)
| `gen_toddler_wail` | child crying wail, huge | "a toddler boy bursts into an enormous cartoon crying wail, extremely loud, rising WAAAAAH, 3 seconds" |
| `gen_giant_inhale` | huge cartoon inhale | "a giant cartoon inhale, a huge gasping breath that sucks in air like a powerful vacuum..." |
| `voz/josh_breathe-dude` | Josh shouting "Breathe, dude! Breathe!" | voice Josh |
| `voz/josh_one-more` | Josh laughing, "One more!" (eleven_v4, 16 credits) | voice Josh |

## funny-stuck-ball (2026-12-14, ElevenLabs, 46 credits)
| `voz/brian_watch-this` | 1.28 s | Brian (Geno, eleven_v4): "[confident] Watch this!" |
| `voz/kyle_ow` | 1.60 s | Kyle (Charlie, eleven_v4): "[gasps] OW!" |
| `voz/kyle_wait-no-aaah` | 2.00 s | Kyle (Charlie, eleven_v4): "[panicked] Wait, no— AAAH!" |
| `gen_flipflop_smack` | 1.00 s | "Crisp comedic cartoon rubber flip-flop sandal slapping a face hard, followed by a quick rubbery boing bounce, dry and close" |
| `gen_rim_creak_pop` | 2.00 s | "Tense metallic basketball rim creaking slowly under heavy weight, followed by one tiny clean comedic rubber pop, dry and close" |


## Meme pack (extracted & normalized from funny-parkour-wall, 2026-12-14, 0 credits)
Reusable viral meme sounds & crisp foley (48 kHz mono WAV, normalized, clean trimmed edges):
| Sound | Length | What it is | Where to use it |
|---|---|---|---|
| `meme_footsteps_run` | 0.82 s | Rapid rhythmic running footsteps on pavement | Chase starts, running sprints |
| `meme_tire_screech` | 0.80 s | Cartoon tire/sneaker brake skid screech | Sudden hard stops, skids, double-takes |
| `meme_police_whistle` | 0.87 s | Shrill loud police officer whistle blast | Police chase, referee foul, stop command |
| `meme_parkour` | 0.54 s | Classic meme shout `"PARKOUR!"` | Parkour jumps, wall runs, absurd stunts |
| `meme_parkour_beat` | 2.07 s | Fast upbeat chase / action rhythm loop | High-speed chases, wall climbs, montage runs |
| `meme_wow` | 0.58 s | Classic amazed `"Wow!"` meme reaction | Stunned/impressed reaction close-ups |
| `meme_window_knock` | 0.40 s | Two crisp knuckles knocking (`toc-toc`) | Knocking on window or door |
| `meme_window_slide` | 0.72 s | Fast sliding window / quick reveal whoosh | Opening a sliding window, quick reveal |
| `meme_your_order` | 0.68 s | Casual delivery line `"Your order."` | Food delivery punchlines / handing over a bag |
| `meme_bag_rustle` | 0.40 s | Crisp paper takeout bag rustle/hand-off | Handing over food/paper bags |
| `meme_cool_beat_drop` | 2.28 s | Iconic cool hip-hop / Thug-Life finale beat drop | Smug/cool punchline reveal & held ending shot |

## funny-my-precious (2026-12-15, ElevenLabs, 37 credits)
| `voz/brian_nooo` | 1.84 s | Brian (Geno, eleven_v4): `"[screaming] NOOOOO!"` (word onset 0.24 s) |
| `voz/brian_my-precious` | 2.32 s | Brian (Geno, eleven_v4): `"[whispering] My... precious..."` (word onset 0.24 s) |
| `voz/nana_were-leaving` | 1.36 s | Nana (Carol, eleven_v4): `"[annoyed] We're leaving."` (word onset 0.16 s) |

## funny-skeleton-backflip (2026-12-15, ElevenLabs, 41.5 credits)
| `voz/brian_too-easy` | 1.60 s | Brian (Geno, eleven_v4): `"[proud] Too easy!"` |
| `voz/brian_wait-come-back` | 2.08 s | Brian (Geno, eleven_v4): `"[panicked] Wait, hey! Come back!"` |
| `voz/brian_my-flight` | 1.60 s | Brian (Geno, eleven_v4): `"[stunned, whispering] My flight..."` |

## speed-balloon (2026-12-16, ElevenLabs eleven_text_to_sound_v2, 33.3 credits)
| `gen_balloon_pump_strain` | 0.48 s | "electric air compressor pump whining louder and faster with tight rubber balloon stretching, squeaking, and creaking under extreme pressure" |
| `gen_balloon_bounce` | 2.00 s | "giant inflated rubber balloon slamming and bouncing twice on outdoor soccer grass with big rubber boing and hollow thump" |
| `gen_supersonic_kick_boom` | 1.00 s | "powerful soccer cleat kicking a giant pressurized rubber ball followed by a massive cinematic sonic boom explosion and high-speed jet whoosh upward" |
| `gen_stadium_siuuu_roar` | 1.00 s | "massive roaring soccer stadium crowd cheering wildly with an echoing triumphant celebratory male athlete shout siuuu in the distance" |


## speed-foam-cups (2026-12-17, NumPy 48 kHz synthesis, 0 credits)
| `meme_vine_boom` | 1.15 s | Punchy viral Vine Boom (sharp low-mid knock + deep reverberant 88->33 Hz sub-bass drop) — deadpan side-eye snaps, awkward freezes, hard impact punches |

## speed-door-slam (2026-12-17, NumPy synth, 0 credits)
| `meme_vine_boom` | 1.45 s | Iconic punchy deep Vine Boom sub-bass drop + transient thump | Side-eye snaps, deadpan reveals, comedic punchlines |
| `meme_metal_pipe` | 1.90 s | Iconic hollow steel Metal Pipe Falling clang + metallic clatter bounces | Heavy steel impacts, slapstick drops, vault doors |

## vet-escape (2026-12-17, ElevenLabs, 30 credits total; CC0 from Openverse for the two ambiences)
| Sound | Length | Prompt / source | Use |
|---|---|---|---|
| `voz/brian_vet_day` | 2.48 s (speech 2.15 s) | eleven_v4, Brian voice `cIfkIMSXHGM2ae7ndy9C`: "[cheerful] Buddy, today is vet day!" (18 cr) | Plano 1, Brian's line; the word "vet" should land on the cut to the dog's reaction |
| `gen_vet_dog_whimper` | 1.48 s | "Small chihuahua dog whimpering nervously, short high-pitched cute whine with a tiny gulp, close and dry" (2 cr). Peak only -24 dB: give it +14 dB gain in the mix | Plano 3 |
| `gen_vet_door_rip` | 2.00 s | "Heavy metal car door being violently ripped off its hinges: loud screeching metal tear, then a big clang as it hits asphalt, cartoon slapstick, close" (3 cr) | Plano 4 |
| `gen_vet_scrape_loop` | 3.00 s loop | "Steady loop of a flat sheet of metal scraping and sliding on asphalt at speed, continuous grinding with crackling sparks, no impacts, no voice" (5 cr). Peak -15 dB, +6 dB gain | Planos 4 (tail), 6, 7 under the sparks |
| `gen_vet_sparkle_ding` | 1.00 s | "Single bright cartoon sparkle ding, tiny glint chime for cool sunglasses appearing, clean and short" (2 cr). Peak -25 dB: +15 dB gain | Plano 7, sunglasses |
| `vet_car_engine_idle` | 10.1 s loop | CC0 'car_idle_loop.wav' by AndrewAlexander (Openverse) | Planos 1–3 |
| `vet_street_traffic` | 30 s loop | CC0 'Authentic Street Sound Cambodia' by FreeToUseSounds (Openverse) | Ambience, whole Roblox part, low |
