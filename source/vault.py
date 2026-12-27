"""Non-musical ambience: sparse movement in a huge stone hall, circular echo tail."""
from pathlib import Path
import numpy as np, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=32000; T=45; N=T*SR
rng=np.random.default_rng(136015)
def bp(x,lo,hi): return sosfilt(butter(3,[lo,hi],btype='bandpass',fs=SR,output='sos'),x)
def place(target,x,sec):
 k=int(sec*SR); ix=(k+np.arange(len(x)))%N; target[ix]+=x
room=np.zeros(N); movement=np.zeros(N)
# Sparse, round, muted footsteps with very little high frequency.
for sec in [4.1,4.76,5.4,16.3,16.96,17.63,18.25,31.4,32.17]:
 tt=np.arange(int(.35*SR))/SR; impulse=(np.sin(2*np.pi*(58*tt-12*tt**2))*.44+bp(rng.normal(size=len(tt)),90,650)*.22)*np.exp(-tt*19)
 place(room,impulse*.24,sec)
# Soft fabric / distant doorway passing: resonant moving air, not static.
for sec,amp,dur,f in [(8.2,.29,2.8,155),(21.4,.20,3.6,220),(37.7,.30,3.9,130)]:
 tt=np.arange(int(dur*SR))/SR; x=rng.normal(size=len(tt)); a=bp(x,f*.60,f*1.9); b=bp(x,450,1000)
 env=np.sin(np.pi*tt/dur)**2
 place(movement,(a*.9+b*.09)*env*amp,sec)
# A tiny room tone well below the moving sounds.
floor=bp(rng.normal(size=N),43,135)*.0015
# Cathedral response: strong hollow early reflections, diffuse long tail.
def reverb(x,ch):
 L=SR*7; tt=np.arange(L)/SR
 ir=bp(rng.normal(size=L),75,1800)*np.exp(-tt/1.45)*.0018
 for ms,amp in [(119,.25),(245,.21),(403,.16),(610,.12),(900,.10),(1350,.075),(1880,.055),(2630,.04),(3470,.022)]:
  k=int((ms+ch*21)*SR/1000)
  ir[k]+=amp
 tail=fftconvolve(x,ir); y=tail[:N].copy();y[:len(tail)-N]+=tail[N:]
 return y
a=np.column_stack([room*.19+movement*.24+reverb(room+movement,c)*1.9+floor for c in (0,1)])
a*=.70/max(np.max(np.abs(a)),1e-8)
p=Path(__file__).parent/'v14'/'hall-vault.wav'
with wave.open(str(p),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes())
