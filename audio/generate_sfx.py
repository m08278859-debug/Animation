#!/usr/bin/env python3
"""Create original procedural sword-fight sound effects; no external samples."""
import math, random, wave, struct
from pathlib import Path

RATE=44100
DURATION=6.0
random.seed(41)
left=[0.0]*int(RATE*DURATION)
def add_tone(start,dur,freq,amp=0.2,kind="sine",sweep=0.0,decay=5.0):
    begin=int(start*RATE); count=min(int(dur*RATE),len(left)-begin)
    phase=0.0
    for i in range(max(0,count)):
        t=i/RATE
        env=(1.0-math.exp(-t*90))*math.exp(-decay*t)
        f=freq+sweep*t
        phase += 2*math.pi*f/RATE
        if kind=="square": v=1 if math.sin(phase)>=0 else -1
        elif kind=="triangle": v=(2/math.pi)*math.asin(math.sin(phase))
        else: v=math.sin(phase)
        left[begin+i] += amp*env*v
def add_noise(start,dur,amp=0.16,decay=8.0,lowpass=0.0):
    begin=int(start*RATE); count=min(int(dur*RATE),len(left)-begin)
    prev=0.0
    for i in range(max(0,count)):
        t=i/RATE; n=random.uniform(-1,1)
        if lowpass:
            prev += lowpass*(n-prev); n=prev
        env=math.exp(-decay*t)*(1-math.exp(-t*100))
        left[begin+i] += amp*env*n
def whoosh(t, pan_gain=1.0):
    add_noise(t,0.42,0.28*pan_gain,5.5,0.28)
    add_tone(t,0.38,520,0.055,"sine",sweep=-850,decay=5)
def clang(t, bright=1.0):
    add_noise(t,0.22,0.34*bright,18,0.65)
    add_tone(t,0.42,1050,0.19*bright,"sine",sweep=-210,decay=4)
    add_tone(t,0.31,1680,0.10*bright,"sine",sweep=-330,decay=7)
    add_tone(t,0.55,430,0.13*bright,"sine",sweep=-90,decay=3)
def thud(t):
    add_tone(t,0.34,95,0.42,"sine",sweep=-55,decay=8)
    add_noise(t,0.12,0.14,28,0.08)
# Low, original arena ambience
add_tone(0,DURATION,54,0.018,"sine",sweep=2,decay=0.04)
add_noise(0,DURATION,0.012,0.08,0.035)
# Footsteps as the fighters close in
for t in (0.35,0.85,1.35,1.85):
    thud(t)
# Sword movement and clashes
whoosh(1.65); clang(2.02,0.85); thud(2.06)
whoosh(2.75); clang(3.08,1.0); thud(3.12)
whoosh(3.85); clang(4.18,0.92); thud(4.22)
# Final weapon ring and short fading tail
add_tone(4.75,0.9,760,0.11,"sine",sweep=-170,decay=2.2)
add_tone(4.76,0.8,1140,0.055,"sine",sweep=-230,decay=3.0)
# soft limiter and mono PCM
peak=max(1e-9,max(abs(x) for x in left))
gain=min(0.92,0.88/peak)
out=Path("audio"); out.mkdir(exist_ok=True)
with wave.open(str(out/"fight_sfx.wav"),"wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    frames=bytearray()
    for x in left:
        v=max(-1,min(1,x*gain))
        frames += struct.pack("<h",int(v*32767))
    w.writeframes(frames)
print("Wrote audio/fight_sfx.wav")
