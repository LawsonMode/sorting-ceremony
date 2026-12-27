"""Original ambient fantasy chamber score; generated from original note data."""
import numpy as np, wave
from pathlib import Path
from scipy.signal import fftconvolve
sr=24000; beat=.82; bars=16; dur=bars*4*beat; n=int((dur+4)*sr); mix=np.zeros((n,2),np.float32)
rng=np.random.default_rng(136)
def hz(m):return 440*2**((m-69)/12)
def pan(x,p):return np.stack((x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)),axis=1)
def place(x,start,amp,p):
 i=int(start*sr); length=min(len(x),n-i)
 if length>0:mix[i:i+length]+=pan(x[:length]*amp,p)
def synth(m,d,kind):
 t=np.arange(int(d*sr))/sr; f=hz(m)
 a=np.minimum(t/.045,1)
 if kind=='bell':
  env=np.minimum(t/.009,1)*np.exp(-t*2.1); return env*(.78*np.sin(2*np.pi*f*t)+.20*np.sin(2*np.pi*f*2.003*t)*np.exp(-t*1.8)+.08*np.sin(2*np.pi*f*3.997*t)*np.exp(-t*3.2)+.07*np.sin(2*np.pi*f*1.48*t)*np.exp(-t*5))
 if kind=='string':
  env=np.minimum(t/.42,1)*np.clip((d-t)/.42,0,1)
  v=.0025*np.sin(2*np.pi*5.1*t); x=np.zeros(len(t))
  for detune in [-.004,0,.0035]:
   phase=2*np.pi*f*(1+detune)*t+v*20
   x+=sum(np.sin(phase*h+h*.31)/(h**1.65) for h in range(1,7))/3
  return env*x*.42
 if kind=='flute':
  env=np.minimum(t/.18,1)*np.clip((d-t)/.2,0,1);ph=2*np.pi*f*t+.55*np.sin(2*np.pi*5*t)
  return env*(np.sin(ph)+.18*np.sin(ph*2)+.035*np.sin(ph*3))*.7
 if kind=='harp':
  return np.minimum(t/.012,1)*np.exp(-t*3.8)*(.8*np.sin(2*np.pi*f*t)+.17*np.sin(2*np.pi*f*2*t)+.09*np.sin(2*np.pi*f*3*t))
# Original 16-bar harmony: D minor/add9 through contrasting modal shifts.
chords=[(50,57,60,64,65),(46,53,57,60,62),(48,55,58,62,64),(45,52,55,59,62),
(50,57,60,64,65),(53,60,64,67,69),(43,50,53,57,60),(45,52,55,59,64),
(46,53,57,60,65),(48,55,58,62,67),(50,57,60,64,69),(55,62,65,69,72),
(46,53,57,60,62),(43,50,53,57,60),(45,52,55,59,64),(50,57,60,64,65)]
# Expressive uneven original celesta gestures and long woodwind answers.
mel=[[(.5,76),(1.5,77),(3,72)],[(.25,74),(2.25,69)],[(.75,72),(2,76),(3.5,79)],[(1,74),(2.75,71)],
[(.5,76),(2,81)],[(.5,79),(1.75,77),(3.25,72)],[(1,74),(2.5,70)],[(.25,76),(2,71)],
[(.5,77),(1.75,81),(3,79)],[(.75,76),(2.5,74)],[(.5,72),(1.5,76),(3,81)],[(1,79),(2.5,74)],
[(.5,77),(2,74)],[(.75,72),(2.5,69)],[(1.25,71),(3,76)],[(.5,74),(2.25,65)]]
for bi,c in enumerate(chords):
 st=bi*4*beat
 for k,m in enumerate(c[:4]):
  place(synth(m if k else m-12,4*beat+.40,'string'),st,.056 if k else .065,[-.52,.5,-.24,.25][k])
 for step,idx in [(0,0),(1.0,2),(1.75,1),(2.75,3),(3.25,2)]:
  place(synth(c[idx]+(12 if idx else 0),2.25,'harp'),st+step*beat,.055,-.32)
 for j,(offset,m) in enumerate(mel[bi]):
  place(synth(m,2.5,'bell'),st+offset*beat,.105*(.9+.1*rng.random()),.33 if j%2 else -.22)
 if bi%2==0:
  for off,m,d in [(1.0,c[3]+12,1.25),(2.5,c[2]+12,1.3)]:
   place(synth(m,d*beat,'flute'),st+off*beat,.035,.2)
# Spacious diffuse stereo reverb without copies of existing recordings.
for ch in range(2):
 ir=np.zeros(int(sr*2.1));ir[0]=1
 for i in range(1,50):
  delay=int(sr*(.025+i*.034+float(rng.uniform(0,.016))))
  ir[delay]=(1 if i%3 else -1)*.105*np.exp(-i/12)
 mix[:,ch]=fftconvolve(mix[:,ch],ir,mode='full')[:n]
# Wrap the tail across the loop boundary and avoid click at each restart.
ln=int(dur*sr);out=mix[:ln].copy();tail=mix[ln:];out[:len(tail)]+=tail
# 50 ms endpoint crossfade produces clean loop; gently suppress hard attacks.
fade=int(.06*sr);out[:fade]*=np.linspace(0,1,fade)[:,None];out[-fade:]*=np.linspace(1,0,fade)[:,None]
out=out/max(1,np.max(np.abs(out))/.72)
with wave.open(str(Path(__file__).parent/'hall-score.wav'),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype('<i2').tobytes())
# Short original reveal accent, layered D minor ninth arpeggio and swelling strings.
mix[:]=0
for i,m in enumerate([62,69,76,77,84,81]):
 place(synth(m,2.4,'bell'),i*.09,.155 if i<4 else .11,(-1)**i*.3)
for i,m in enumerate([38,50,57,60,64,65,69]):
 place(synth(m,2.5,'string'),.05+i*.05,.10,.25*(-1)**i)
for x in [0,1]:
 mix[:,x]=fftconvolve(mix[:,x],ir,mode='full')[:n]
rv=mix[:int(4.5*sr)].copy()
rv[-1200:]*=np.linspace(1,0,1200)[:,None];rv=rv/max(np.max(np.abs(rv))/.72,.0001)
with wave.open(str(Path(__file__).parent/'reveal.wav'),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((rv*32767).astype('<i2').tobytes())
