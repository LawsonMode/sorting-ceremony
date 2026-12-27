"""Mix the user-approved natural voiceover recordings with the original fanfares.
Input files natural-{house}.mp3 are the original provider-created voice clips."""
from pathlib import Path
import subprocess,wave
import numpy as np
from scipy.signal import butter,sosfilt
p=Path(__file__).parent;out=p/'v17';SR=32000
def read(path):
 with wave.open(str(path)) as w:
  return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float).reshape(-1,w.getnchannels())/32768,w.getframerate()
for h in ('gryffindor','slytherin','ravenclaw','hufflepuff'):
 # Preserve speaker's natural pitch and vocal character; only open the pacing a little.
 inp=out/('natural-'+h+'.mp3');wav=out/('natural-'+h+'.wav')
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(inp),'-af','atempo=0.87','-ar',str(SR),'-ac','1',str(wav)],check=True)
 voice,rate=read(wav);x=voice[:,0]
 x=sosfilt(butter(2,75,btype='highpass',fs=SR,output='sos'),x)
 x*=.86/max(np.max(np.abs(x)),1e-6)
 # Long spatial tail, but direct voice leads at full clarity.
 f,fr=read(p/'v14'/('fanfare-'+h+'.wav'));assert fr==SR
 delay=int((len(x)/SR+.30)*SR)
 a=np.zeros((delay+len(f),2))
 a[delay:]+=f*.83
 for c in (0,1):
  a[:len(x),c]+=x*.88
  for ms,amp in [(119,.20),(266,.15),(430,.10),(680,.072),(970,.050),(1480,.033),(2100,.017)]:
   k=int((ms+c*14)*SR/1000);a[k:k+len(x),c]+=x*amp
 a*=min(1,.94/max(np.max(np.abs(a)),1e-6))
 with wave.open(str(out/('natural-reveal-'+h+'.wav')),'wb') as w:
  w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes())
