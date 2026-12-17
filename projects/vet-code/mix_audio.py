"""Sound for vet-code (383 frames = 12.77 s). Shot starts (s): s1 0, s2 1.4, s3 2.6, s4 3.7, s5 5.7, s6 6.5, s7 7.9, s8 9.7, s9 10.17.
Brian's line "Buddy, today is vet day!": the word "vet" bursts at 1.45 s of the file, so the line starts at 0 and "vet" lands on the cut to the dog (1.4 s)."""
import sys; sys.path.insert(0, "scripts")
from remix_audio import Mix

m = Mix(383 / 30)
voice = m.load("voz/brian_vet_day"); engine = m.load("vet_car_engine_idle"); street = m.load("vet_street_traffic")
whimper = m.load("gen_vet_dog_whimper"); rip = m.load("gen_vet_door_rip"); scrape = m.load("gen_vet_scrape_loop"); ding = m.load("gen_vet_sparkle_ding")
sting = m.load("gen_shock_sting"); wow = m.load("meme_wow"); cheer = m.load("crowd_cheer"); pop = m.load("pop_soft"); wh = m.load("whoosh_quick"); wh2 = m.load("whoosh_air")
R = m.ramp

m.loop(street, 0, 12.76, R([(0, -24), (3.6, -24), (3.9, -15), (9.7, -15), (10.2, -26), (12.76, -28)]))          # the street opens up when the door comes off
m.loop(engine, 0, 3.9, R([(0, -12), (2.3, -12), (2.4, -34), (2.65, -34), (2.7, -13), (3.6, -13), (3.9, -40)]))   # engine in the car; drops for the quarter second of silence before the whimper
m.loop(engine, 10.17, 12.76, R([(10.17, -30), (12.76, -30)]))                                                    # the car is back for the deadpan
m.put(voice, 0.0, -1)                                                                                           # "vet" lands on the cut to Buddy at 1.4 s
m.put(whimper, 2.62, 14, fade=0.04)                                                                              # shot 3, nervous whine
m.put(rip, 4.25, 0, fade=0.03)                                                                                   # door torn off
m.put(wh, 3.65, -10, length=0.5)
m.loop(scrape, 4.9, 9.95, R([(4.9, -14), (5.6, -9), (6.5, -9), (8.0, -12), (9.7, -6), (9.95, -40)]))            # door surfing on the road, loud on the spark wipe
m.put(sting, 5.7, -4, length=1.2, fade=0.05)                                                                     # Brian's shock
m.put(wh2, 6.45, -10, length=0.6)
m.put(wow, 6.9, -8, length=1.0)                                                                                  # the pets turn to look
m.put(cheer, 7.2, -14, length=1.2, fade=0.1)
m.put(ding, 8.43, 15, fade=0.01)                                                                                 # sunglasses glint, shot 7 frame 16
m.put(wh, 9.62, -6, length=0.4)                                                                                  # spark wipe
m.put(pop, 11.37, -8)                                                                                            # tongue out on the last shot
m.write("projects/vet-code/roblox_audio.wav")
