"""Original fantasy orchestral chamber cue; no external composition or recording.
Render original note events using the locally installed GM soundfont via FluidSynth."""
import ctypes as C, ctypes.util, math, wave
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve
F=C.CDLL(ctypes.util.find_library('fluidsynth'))
def bind(n,args,ret=C.c_int):
    f=getattr(F,n);f.argtypes=args;f.restype=ret;return f
P=C.c_void_p; I=C.c_int; D=C.c_double
newsettings=bind('new_fluid_settings',[],P)
setnum=bind('fluid_settings_setnum',[P,C.c_char_p,D])
setsint=bind('fluid_settings_setint',[P,C.c_char_p,I])
newsynth=bind('new_fluid_synth',[P],P)
sfload=bind('fluid_synth_sfload',[P,C.c_char_p,I])
program=bind('fluid_synth_program_select',[P,I,I,I,I])
cc=bind('fluid_synth_cc',[P,I,I,I])
noteon=bind('fluid_synth_noteon',[P,I,I,I])
noteoff=bind('fluid_synth_noteoff',[P,I,I])
write=bind('fluid_synth_write_s16',[P,I,P,I,I,P,I,I])
delsynth=bind('delete_fluid_synth',[P],None)
delsettings=bind('delete_fluid_settings',[P],None)
SR=32000
SF=b'/usr/share/sounds/sf2/TimGM6mb.sf2'
# Channel: instrument, pan, relative volume. GM samples provide actual instrumental timbres.
instruments={0:(48,36,101),1:(49,88,91),2:(40,48,72),3:(42,68,94),4:(60,76,78),5:(73,38,81),6:(68,84,74),7:(71,57,77),8:(46,34,84),9:(8,84,76),10:(9,96,65),11:(47,64,68),12:(56,82,62),13:(57,47,60),14:(43,55,86),15:(70,75,71)}
def music(events,length,path,loop=False):
    settings=newsettings();setnum(settings,b'synth.sample-rate',float(SR));setnum(settings,b'synth.gain',0.55)
    setnum(settings,b'synth.reverb.room-size',0.8);setnum(settings,b'synth.reverb.level',0.42)
    setsint(settings,b'synth.chorus.active',1)
    synth=newsynth(settings);bank=sfload(synth,SF,1)
    if bank<0:raise ValueError('Soundfont unavailable')
    for ch,(pr,pan,vol) in instruments.items():
        program(synth,ch,bank,0,pr);cc(synth,ch,10,pan);cc(synth,ch,7,vol);cc(synth,ch,91,65)
    ev=sorted(events,key=lambda e:(e[0],e[1]))
    end=int((length+3.2)*SR);dum=np.zeros((end,2),dtype=np.int16)
    cur=0
    def block(t):
        nonlocal cur
        t=min(end,max(cur,t)); ns=t-cur
        if ns:
            arr=dum[cur:t];addr=arr.ctypes.data
            if write(synth,ns,addr,0,2,addr,1,2)!=0:raise RuntimeError('Renderer error')
            cur=t
    for t,on,ch,n,v in ev:
        block(int(t*SR))
        if on:noteon(synth,ch,n,v)
        else:noteoff(synth,ch,n)
    block(end);delsynth(synth);delsettings(settings)
    a=dum.astype(np.float32)/32768
    if loop:
        stop=int(length*SR)
        tail=a[stop:];a=a[:stop].copy();a[:len(tail)]+=tail
        fades=1200;a[:fades]*=np.linspace(0,1,fades)[:,None];a[-fades:]*=np.linspace(1,0,fades)[:,None]
    else:
        fades=2600;a[-fades:]*=np.linspace(1,0,fades)[:,None]
    peak=max(np.max(np.abs(a)),.001);a*=.82/peak
    pcm=(np.clip(a,-.98,.98)*32767).astype('<i2')
    with wave.open(str(path),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
def score():
    beat=60/88 # 4/4, gentle movement rather than a borrowed theme
    chords=[
    (50,57,60,64,65),(46,53,57,60,62),(48,55,58,62,64),(45,52,55,59,62),
    (50,57,60,64,65),(53,60,64,67,69),(43,50,53,57,60),(45,52,55,59,64),
    (46,53,57,60,65),(48,55,58,62,67),(50,57,60,64,69),(55,62,65,69,72),
    (46,53,57,60,62),(43,50,53,57,60),(45,52,55,59,64),(50,57,60,64,65),
    (53,60,64,67,69),(55,62,65,69,72),(46,53,57,60,65),(48,55,58,62,64),
    (50,57,60,64,65),(43,50,53,57,62),(45,52,55,59,64),(50,57,60,64,65)]
    phrases=[
    [(0.5,76,1.0),(1.75,77,.55),(2.5,72,1.35)],[(.25,74,1.65),(2.5,69,1.25)],
    [(.75,72,.75),(1.75,76,1.25),(3.25,79,.50)],[(.25,74,1.55),(2.25,71,1.6)],
    [(0.5,76,1.1),(2,81,1.5)],[(.5,79,.7),(1.5,77,1),(3,72,.85)],
    [(0,74,1.5),(2.25,70,1.5)],[(.25,76,1.5),(2.2,71,1.4)],
    [(.25,77,1.15),(1.75,81,.7),(2.5,79,1.4)],[(.5,76,1.1),(2.0,74,1.8)],
    [(0,72,.8),(1,76,.85),(2.25,81,1.6)],[(0.5,79,1.1),(2.0,74,1.7)],
    [(0,77,1.5),(2.1,74,1.65)],[(0,72,1.2),(2.0,69,1.8)],
    [(.5,71,1.1),(1.9,76,1.7)],[(.5,74,1.5),(2.4,65,1.3)],
    [(.25,69,2.0),(2.7,72,1.05)],[(0.4,77,1.25),(2,74,1.7)],
    [(0,72,1.65),(2,70,1.7)],[(.5,72,.9),(1.5,76,.9),(2.7,74,1.05)],
    [(.5,76,1.2),(2.1,77,1.6)],[(0,74,1.75),(2.3,69,1.4)],
    [(.25,71,.8),(1.3,76,1.2),(2.7,74,1.0)],[(0.1,74,1.75),(2.5,65,1.1)]]
    events=[]
    def add(ch,n,start,d,velocity):
        if not 0<=n<128:return
        t=start*beat;events.append((t,1,ch,n,velocity));events.append(((start+d)*beat,0,ch,n,0))
    for i,(c,mel) in enumerate(zip(chords,phrases)):
        bar=i*4; arc=1 if 8<=i<=15 else 0
        # Rich sustained divisi strings; cello/bass counterline responds independently.
        for j,n in enumerate([c[1],c[2],c[3],c[4]]):
            add(0,n,bar+.03*j,3.84-.03*j,49+arc*8+(j%2)*3)
        for j,n in enumerate([c[1]+12,c[2]+12,c[3]+12]):
            add(1,n,bar+.03*j,3.8-.03*j,42+arc*6)
        add(3,c[0],bar,1.75,61+arc*5);add(3,c[1]-12,bar+2,1.75,53+arc*6)
        add(14,c[0]-12,bar,3.76,48+arc*6)
        # Harp arpeggios and quiet celesta gestures form the magical movement of the cue.
        for k,j in enumerate([0,2,1,3,2,4,1,3]):
            add(8,c[j]+(12 if j else 0),bar+k*.5,.38,49+(k%2==0)*7+arc*4)
        for j,(offset,n,dur) in enumerate(mel):
            lead=5 if i%4 in (0,1) else 7 if i%4==2 else 6
            if arc:lead=2 if i%2==0 else 5
            add(lead,n,bar+offset,dur,72+arc*9)
            if i<8 or 16<=i<=21:
                add(9,n+(12 if j==1 and i%2==0 else 0),bar+offset,.65,53+arc)
            if arc:
                add(2,n-12,bar+offset+.02,dur-.04,64)
                if j==0:add(10,n+12,bar+offset+.03,.55,45)
        if i%2==1:
            add(15,c[1]-12,bar+.75,.95,54);add(15,c[2]-12,bar+2.3,1.5,53)
        if arc or i in (6,7,18,19,22,23):
            add(4,c[1],bar+.35,3.36,68 if arc else 54)
            add(4,c[3],bar+1.2,2.68,58 if arc else 52)
        if i in (7,11,15,19,23):
            add(11,c[0]-12,bar+3.3,.5,63)
        if i in (8,12):
            add(11,c[0]-12,bar,.8,70)
            add(4,c[2],bar,.95,74)
    return events,len(chords)*4*beat

def finale():
    # New, short cinematic reveal: a distinct ascending chord gesture, not a film motif.
    beat=.66;events=[]
    def add(ch,n,start,d,v):
        events.extend([(start*beat,1,ch,n,v),((start+d)*beat,0,ch,n,0)])
    chords=[(46,53,57,62,65),(48,55,60,64,67),(50,57,64,65,69)]
    for i,c in enumerate(chords):
        start=i*.78
        for ch,notes,vel in [(0,c[1:],72+i*5),(1,[c[1]+12,c[2]+12,c[3]+12],67+i*5),(4,[c[1],c[3]],78+i*4),(12,[c[4]],73+i*4),(13,[c[0],c[2]],66+i*4),(3,[c[0]],75)]:
            for n in notes:add(ch,n,start,.70 if i<2 else 3.0,vel)
        add(14,c[0]-12,start,.68 if i<2 else 3,70)
        add(8,c[3]+12,start,.53,81);add(9,c[4]+12,start+.10,.68,85);add(11,c[0]-12,start,.7,75+i*7)
    for i,n in enumerate([77,81,84,88,89]):
        add(5,n,1.58+i*.18,.72,86);add(10,n+12,1.58+i*.18,.42,67)
    return events,4.8
if __name__=='__main__':
    out=Path(__file__).parent
    ev,d=score();music(ev,d,out/'orchestra-hall.wav',loop=True)
    ev,d=finale();music(ev,d,out/'orchestra-reveal.wav')

# Four original mini themes: each starts with its own trumpet-led heraldic
# fanfare, then settles into a looping instrumental house atmosphere.
def house_theme(house):
    spec={
      'gryffindor':(100,[(50,57,62,66),(55,62,67,71),(47,54,59,62),(45,52,57,61),(50,57,62,66),(55,62,66,71),(45,52,57,64),(50,57,62,66)],
       [[(0,74,.78),(1,78,.8),(2.3,81,1.5)],[(0,79,1.1),(1.35,74,.65),(2.2,71,1.5)],[(.25,74,.75),(1.4,78,.75),(2.6,83,1.1)],[(.0,81,1.1),(1.5,76,.95),(2.7,73,1.2)],[(0,74,.75),(1.1,78,.75),(2.1,81,1.75)],[(0,79,1.4),(1.75,83,1.8)],[(0,76,.95),(1.4,73,.9),(2.6,76,1.2)],[(.1,78,1.25),(1.7,74,2.0)]],4),
      'slytherin':(82,[(52,59,64,67),(48,55,60,64),(50,57,62,66),(47,54,59,62),(52,59,64,67),(45,52,57,60),(47,54,59,63),(52,59,64,67)],
       [[(.4,71,1.3),(2.1,67,1.35)],[(.2,72,.7),(1.2,76,1.1),(2.8,67,.9)],[(.4,69,1.2),(2.0,74,1.55)],[(.3,71,2.0),(2.8,66,.85)],[(.0,64,1.25),(1.4,67,.95),(2.7,71,1.05)],[(.3,72,1.35),(2.1,69,1.4)],[(.4,66,.75),(1.45,71,1.1),(2.9,75,.85)],[(.2,71,2.1),(2.7,64,1.0)]],6),
      'ravenclaw':(90,[(53,60,65,69),(55,62,67,71),(50,57,62,65),(48,55,60,64),(53,60,65,69),(57,64,69,72),(55,62,67,71),(53,60,65,69)],
        [[(.0,77,.8),(1.1,81,1.0),(2.5,79,1.25)],[(.2,83,1.45),(2.1,79,1.5)],[(0,77,.65),(0.9,74,1.05),(2.3,81,1.5)],[(.25,76,1.5),(2.1,72,1.5)],[(0,77,1.0),(1.2,81,.6),(2.2,84,1.5)],[(.0,81,.85),(1.2,84,1.0),(2.5,76,1.25)],[(.15,79,.75),(1.1,83,1.0),(2.55,74,1.15)],[(.3,81,1.35),(2.1,77,1.6)]],5),
      'hufflepuff':(96,[(55,62,67,71),(52,59,64,67),(48,55,60,64),(50,57,62,66),(55,62,67,71),(48,55,64,67),(50,57,62,66),(55,62,67,71)],
        [[(.0,71,.75),(.95,74,1.0),(2.2,67,1.55)],[(.2,70,.75),(1.25,67,.85),(2.4,64,1.4)],[(0,67,.8),(1.0,72,1.2),(2.45,76,1.3)],[(.2,74,.9),(1.3,69,.8),(2.45,66,1.2)],[(.0,71,.8),(1.15,74,.8),(2.3,79,1.4)],[(.2,76,1.2),(1.7,72,.85),(2.75,67,.95)],[(0,69,1.0),(1.35,74,1.0),(2.75,66,.95)],[(.1,71,1.3),(1.7,67,1.85)]],7)
    }
    bpm,chords,melody,lead=spec[house];beat=60/bpm;events=[]
    def add(ch,n,start,d,v):events.extend([(start*beat,1,ch,n,v),((start+d)*beat,0,ch,n,0)])
    for i,(chord,mel) in enumerate(zip(chords,melody)):
        start=i*4
        for j,n in enumerate(chord):add(0,n,start+j*.015,3.71-j*.015,56 if house=='gryffindor' else 48)
        for j,n in enumerate(chord[1:3]):add(1,n+12,start+j*.08,3.72-j*.08,43)
        add(14,chord[0]-12,start,3.7,54);add(3,chord[0],start,1.62,62);add(3,chord[1]-12,start+2,1.72,55)
        for j,k in enumerate([0,1,2,3,1,2,3,2]):
            add(8,chord[k]+(12 if k else 0),start+j*.5,.38,55 if house=='ravenclaw' else 44)
        for j,(off,n,d) in enumerate(mel):
            add(lead,n,start+off,d,83 if house=='gryffindor' else 76)
            if house in ('ravenclaw','hufflepuff'):add(9,n,start+off,.41,52)
            if house=='gryffindor':add(2,n-12,start+off+.01,d-.02,64)
            if house=='slytherin' and i%2==0:add(15,n-12,start+off,d,64)
        if i in (1,3,5,7):add(4,chord[2]-12,start+.1,3.65,58 if house!='gryffindor' else 71)
        if house=='gryffindor' and i in (0,2,4,6):add(11,chord[0]-12,start,.65,65)
    return events,8*4*beat

def house_fanfare(house):
    # Differentiated, newly composed trumpet calls. All use the same ceremonial
    # instrumentation but have their own pitches, rhythms, and supporting harmony.
    calls={
     'gryffindor':([(0,74,.40),(.52,81,.40),(1.06,78,.42),(1.57,86,.85),(2.55,81,.40),(3.04,90,1.2)],[(50,57,62,66),(55,62,67,71),(50,57,62,66)]),
     'slytherin': ([(0,76,.62),(.76,71,.35),(1.19,79,.55),(1.95,75,.42),(2.47,83,.45),(3.05,88,1.1)],[(52,59,64,67),(47,54,59,63),(52,59,64,67)]),
     'ravenclaw': ([(0,77,.35),(.48,84,.35),(.95,81,.8),(1.95,88,.35),(2.45,86,.45),(3.0,89,1.2)],[(53,60,65,69),(55,62,67,71),(53,60,65,69)]),
     'hufflepuff': ([(0,79,.5),(.65,74,.45),(1.2,71,.45),(1.75,76,.5),(2.4,81,.42),(3.0,86,1.22)],[(55,62,67,71),(50,57,62,66),(55,62,67,71)])
    }
    motif,chords=calls[house];ev=[]
    def add(ch,n,start,d,v):ev.extend([(start,1,ch,n,v),((start+d),0,ch,n,0)])
    for j,(start,n,d) in enumerate(motif):
        add(12,n,start,d,98 if j==5 else 93) # trumpet lead
        add(4,n-12,start+.014,d-.02,91)
        add(13,n-12,start+.03,d-.04,74)
        if j in (0,2,5):add(11,chords[0 if j<2 else 1 if j<5 else 2][0]-12,start,.58,80)
        if j>=3:
            add(2,n+12 if n+12<100 else n,start+.04,d-.05,82)
            add(10,n+12,start+.03,.30,70)
    for j,c in enumerate(chords):
        st=[0,1.20,2.95][j];dur=[1.15,1.65,1.4][j]
        for ch,ns,v in [(0,c,78),(1,[c[1]+12,c[2]+12],74),(3,[c[0]],77),(14,[c[0]-12],79),(4,c[1:3],86),(13,[c[0],c[2]],72),(12,[c[3]],65)]:
            for n in ns:add(ch,n,st,dur,v)
    return ev,4.5

if __name__=='__main__':
    for house in ('gryffindor','slytherin','ravenclaw','hufflepuff'):
        e,d=house_theme(house);music(e,d,out/('theme-'+house+'.wav'),loop=True)
        e,d=house_fanfare(house);music(e,d,out/('fanfare-'+house+'.wav'))
