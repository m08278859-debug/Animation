#!/usr/bin/env python3
"""Create an original 35-second cinematic ambient score (no external samples)."""
import math, random, wave, struct
from pathlib import Path

RATE=44100
DURATION=35.0
N=int(RATE*DURATION)
random.seed(17)
mix=[0.0]*N

def tone(start,dur,freq,amp=0.05,sweep=0.0,decay=0.0):
    begin=int(start*RATE); count=min(int(dur*RATE),N-begin)
    phase=0.0
    for i in range(max(0,count)):
        t=i/RATE
        env=(1.0-math.exp(-t*2.5))*math.exp(-decay*t)
        phase += 2*math.pi*(freq+sweep*t)/RATE
        mix[begin+i] += amp*env*math.sin(phase)

def swell(start,dur,amp=0.035):
    begin=int(start*RATE); count=min(int(dur*RATE),N-begin)
    prev=0.0
    for i in range(max(0,count)):
        t=i/RATE
        prev += 0.035*(random.uniform(-1,1)-prev)
        env=(math.sin(math.pi*t/dur)**2) if dur else 0
        mix[begin+i] += amp*env*prev

# Soft low drone with a slow evolving chord progression.
tone(0,DURATION,55,.035,sweep=1.2,decay=.008)
chords=[(110,164.81,220),(98,146.83,196),(82.41,123.47,164.81),(110,164.81,220),(130.81,196,261.63)]
for idx,base in enumerate(range(0,35,7)):
    for j,f in enumerate(chords[idx]):
        tone(base,7.2,f,.025/(j+1),sweep=(.12 if j%2==0 else -.08),decay=.015)
    tone(base,5.5,base and (330+idx*22) or 330,.012,sweep=-2.0,decay=.18)
# Gentle rhythmic pulse and airy transitions as the camera changes.
for t in [0.5,2.5,4.5,6.5,8.5,10.5,12.5,14.5,16.5,18.5,20.5,22.5,24.5,26.5,28.5,30.5,32.5,34.0]:
    tone(t,.55,72,.045,sweep=-18,decay=3.8)
for t in [7.5,14.5,21.5,28.5]:
    swell(t,2.5,.10)
    tone(t,2.2,523.25,.018,sweep=80,decay=1.2)
# Synchronized original combat sound design: airy swings, metal contacts and grounded footfalls.
# Contact beats align with the authored visual clash moments at 12.5s, 20s and 27.5s.
def noise_burst(start, dur, amp, highpass=0.0, decay=10.0):
    begin=int(start*RATE); count=min(int(dur*RATE),N-begin)
    prev=0.0
    for i in range(max(0,count)):
        t=i/RATE
        raw=random.uniform(-1.0,1.0)
        prev=0.72*prev+0.28*raw
        env=math.exp(-decay*t)
        mix[begin+i] += amp*env*(prev*(1.0-highpass)+raw*highpass)

def metallic_clash(start, strength=1.0):
    # Short bright bell-like partials plus a tight noisy transient.
    tone(start,0.42,1180,.12*strength,sweep=-210,decay=9.0)
    tone(start,0.58,1760,.075*strength,sweep=-330,decay=7.0)
    tone(start,0.30,2460,.035*strength,sweep=-520,decay=12.0)
    noise_burst(start,0.075,.095*strength,highpass=.92,decay=38.0)
    tone(start+0.035,0.24,220,.045*strength,sweep=-90,decay=13.0)

def sword_swoosh(start, dur=0.38, strength=1.0):
    noise_burst(start,dur,.055*strength,highpass=.78,decay=5.0)
    tone(start,dur,310,.025*strength,sweep=420,decay=4.0)

# Fast movement accents and three clearly synchronized sword-contact accents.
for t in (10.9, 18.4, 25.9):
    sword_swoosh(t,0.42,.9)
for t in (12.5, 20.0, 27.5):
    metallic_clash(t,1.0)
    tone(t+0.08,.42,82,.10,sweep=-36,decay=8.0)
# Soft, spaced footstep thumps during the approach.
for t in (1.0,1.55,2.1,2.65,3.2,3.75,4.3,4.85,5.4,5.95):
    tone(t,.12,68,.055,sweep=-24,decay=20.0)
    noise_burst(t,.045,.018,highpass=.25,decay=45.0)

# Smooth fade-in/out and soft limiter.
for i in range(N):
    t=i/RATE
    fade=min(1.0,t/1.4,(DURATION-t)/2.0)
    mix[i]*=max(0.0,fade)
peak=max(1e-9,max(abs(x) for x in mix))
gain=min(1.0,.82/peak)
out=Path("audio"); out.mkdir(exist_ok=True)
with wave.open(str(out/"cinematic_ambience.wav"),"wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    frames=bytearray()
    for x in mix:
        v=max(-1,min(1,x*gain))
        frames += struct.pack("<h",int(v*32767))
    w.writeframes(frames)
print("Wrote 35-second audio/cinematic_ambience.wav")
