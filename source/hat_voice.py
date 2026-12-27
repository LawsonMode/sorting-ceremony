"""Render an original gravelly ceremonial announcer using local Flite AWB.
The voice is not a recording or clone of a film actor."""
import subprocess,wave
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly,butter,sosfilt
p=Path(__file__).parent
out=p/'v17';out.mkdir(exist_ok=True)
SR=32000
houses={'gryffindor':'Griffin door!','slytherin':'Slytherin!','ravenclaw':'Raven claw!','hufflepuff':'Huffle puff!'}
def wavread(path):
 with wave.open(str(path)) as w:
  return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float).reshape(-1,w.getnchannels())/32768,w.getframerate()
for h,word in houses.items():
 voice=out/(h+'-voice.wav')
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i',f"flite=text='{word}':voice=awb",str(voice)],check=True)
 x,s=wavread(voice);x=x[:,0]
 # Time/pitch shape: lower and slower, emphasize articulation with mild
 # saturation, irregular low-level rasp, and a vaulted stone echo.
 x=resample_poly(x,32,14)
 x=sosfilt(butter(2,[95,4600],btype='bandpass',fs=SR,output='sos'),x)
 x=np.tanh(x*2.7);x*=.82/max(np.max(np.abs(x)),1e-6)
 f,rate=wavread(p/'v14'/('fanfare-'+h+'.wav'))
 assert rate==SR
 delay=int((len(x)/SR+.24)*SR)
 a=np.zeros((delay+len(f),2))
 a[delay:]+=f*.88
 for c in (0,1):
  a[:len(x),c]+=x*.82
  for ms,amp in [(115,.16),(244,.12),(445,.09),(701,.065),(1100,.038),(1730,.023)]:
   k=int((ms+c*16)*SR/1000);a[k:k+len(x),c]+=x*amp
 peak=np.max(np.abs(a));a*=min(1,.91/max(peak,1e-6))
 with wave.open(str(out/('announcement-'+h+'.wav')),'wb') as w:
  w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes())
