"""Voice B revision: weathered tone, slight vocal irregularity, minimal room reflection.
Inputs v21/{house}-raw.mp3 are user-approved fancy voice style recordings."""
import subprocess,wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
p=Path(__file__).parent;out=p/'v21';SR=32000
def read(path):
 with wave.open(str(path)) as w:return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float).reshape(-1,w.getnchannels())/32768,w.getframerate()
for h in ('gryffindor','slytherin','ravenclaw','hufflepuff'):
 raw=out/(h+'-raw.mp3');wav=out/(h+'-voice.wav')
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(raw),'-af','aresample=32000,asetrate=26880,aresample=32000,atempo=0.91,highpass=f=75,acompressor=threshold=0.07:ratio=3:attack=5:release=90','-ar','32000','-ac','1',str(wav)],check=True)
 x,r=read(wav);x=x[:,0];x/=max(np.max(np.abs(x)),1e-6)
 t=np.arange(len(x))/SR
 # Mild irregular pitch drift and roughness rather than a mechanical effect.
 wobble=.0011*np.sin(2*np.pi*4.5*t)+.0004*np.sin(2*np.pi*17.3*t)
 x=np.interp(np.arange(len(x))+SR*wobble,np.arange(len(x)),x,left=0,right=0)
 y=np.tanh(x*2.5)
 phase=2*np.pi*(34*t+.8*np.sin(2*np.pi*2.1*t))
 y*=1+.092*np.sin(phase)+.035*np.sin(phase*1.41)
 rng=np.random.default_rng(999)
 breath=sosfilt(butter(2,[600,2300],fs=SR,btype='bandpass',output='sos'),rng.normal(size=len(y)))
 y+=breath*.023*np.sqrt(np.abs(y))
 y*=.88/max(np.max(np.abs(y)),1e-6)
 fan,rate=read(p/'v14'/('fanfare-'+h+'.wav'));assert rate==SR
 delay=int(len(y)+.18*SR);a=np.zeros((delay+len(fan),2));a[delay:]+=fan*.87
 for c in (0,1):
  a[:len(y),c]+=y*.96
  for ms,g in [(48,.065),(112,.036),(195,.019)]:
   i=int((ms+c*7)*SR/1000);a[i:i+len(y),c]+=y*g
 a*=min(1,.94/max(np.max(np.abs(a)),1e-6))
 for name,z in [('elder-reveal-'+h,a),('elder-voice-'+h,a[:len(y)+int(.25*SR)])]:
  with wave.open(str(out/(name+'.wav')),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((z*32767).astype('<i2').tobytes())
