"""Great Hall, restrained nonmusical soundscape: distant timber under tension."""
from pathlib import Path
import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=32000;N=SR*62; rng=np.random.default_rng(136016)
def bp(x,lo,hi):return sosfilt(butter(3,[lo,hi],btype='bandpass',fs=SR,output='sos'),x)
def add(track,x,s):
 idx=(int(s*SR)+np.arange(len(x)))%N;track[idx]+=x
dry=np.zeros(N)
# Each timber strain has irregular catch-and-release friction, short resonant
# groans, and small clicks. No musical bed or continuous wind/noise.
for sec,amp,dur,base in [(7.4,.46,2.1,115),(20.7,.28,1.2,178),(41.3,.38,2.4,92),(53.9,.25,.85,146)]:
 t=np.arange(int(dur*SR))/SR;x=rng.normal(size=len(t));env=np.sin(np.pi*t/dur)**1.7
 grain=bp(x,110,1570)*(.55+.45*np.sin(2*np.pi*(4.1*t+2.7*t*t)))**2
 f=base*(1-.29*t/dur)+10*np.sin(2*np.pi*.8*t)
 ph=2*np.pi*np.cumsum(f)/SR
 rub=(np.sin(ph)+.28*np.sin(2.31*ph)+.13*np.sin(4.47*ph))*.043
 creak=(grain*.11+rub)*env
 for offs in rng.uniform(.15,dur-.1,4):
  k=int(offs*SR);m=min(int(.06*SR),len(t)-k);tt=np.arange(m)/SR
  creak[k:k+m]+=bp(rng.normal(size=m),140,2200)*np.exp(-tt*48)*.13
 add(dry,creak*amp,sec)
# One very distant, slow air displacement in a full minute.
t=np.arange(int(3.3*SR))/SR;air=bp(rng.normal(size=len(t)),105,400)*np.sin(np.pi*t/3.3)**3*.038
add(dry,air,32.2)
# Two muffled, far-away footfalls.
for sec in (13.1,13.84):
 t=np.arange(int(.22*SR))/SR;x=(np.sin(2*np.pi*63*t)*.08+bp(rng.normal(size=len(t)),100,600)*.06)*np.exp(-t*22);add(dry,x*.25,sec)
# Vast room, irregular echoes. True silence between events except minute room tone.
def reflect(ch):
  t=np.arange(SR*7)/SR
  ir=bp(rng.normal(size=len(t)),70,1300)*np.exp(-t/1.35)*.00165
  for ms,a in [(122,.25),(251,.20),(462,.16),(713,.1),(1110,.075),(1695,.052),(2460,.028),(3650,.016)]:
   ir[int((ms+ch*21)*SR/1000)]+=a
  wet=fftconvolve(dry,ir);out=wet[:N].copy();out[:len(wet)-N]+=wet[N:]
  return dry*.26+out*1.65+bp(rng.normal(size=N),52,140)*.000035
a=np.column_stack([reflect(0),reflect(1)]);a*=.54/max(np.max(np.abs(a)),1e-8)
p=Path(__file__).parent/'v14'/'hall-rafters.wav'
with wave.open(str(p),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes())
