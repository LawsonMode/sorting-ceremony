"""Original ceremonial brass fanfares and non-musical vaulted-hall ambience."""
from pathlib import Path
from orchestra import music, house_fanfare, instruments, SR
import numpy as np
import wave
from scipy.signal import butter, sosfilt, fftconvolve
out=Path(__file__).parent/'v14'
out.mkdir(exist_ok=True)
# Dedicated brass section: strip out the score's non-brass accompaniment.
instruments[12]=(56,64,118); instruments[4]=(56,38,91); instruments[13]=(57,87,78)
for house in ('gryffindor','slytherin','ravenclaw','hufflepuff'):
    e,d=house_fanfare(house)
    e=[x for x in e if x[2] in (12,4,13)]
    music(e,d,out/('fanfare-'+house+'.wav'))
# Non-verbal crowd texture, air, sparse footsteps and soft fireplace crackle.
rng=np.random.default_rng(136)
n=SR*40
t=np.arange(n)/SR
def band(lo,hi):
    return sosfilt(butter(3,[lo,hi],btype='bandpass',fs=SR,output='sos'),rng.normal(size=n))
air=band(45,350)*.022+band(500,1850)*.009
crowd=np.zeros(n)
for j in range(12):
    env=(.5+.5*np.sin(2*np.pi*(.08+j*.019)*t+rng.uniform(0,6.28)))**3
    crowd+=band(130+j*9,750+j*53)*env*.008
dry=air+crowd
for sec in (4.3,4.81,5.36,12.7,13.29,13.91,20.8,21.34,31.5,32.0,32.51):
    k=int(sec*SR);tt=np.arange(int(.24*SR))/SR
    hit=(np.sin(2*np.pi*75*tt)*.06+rng.normal(size=len(tt))*.025)*np.exp(-tt*26)
    dry[k:k+len(hit)]+=hit
for sec in rng.uniform(.2,39.5,85):
    k=int(sec*SR);tt=np.arange(int(.08*SR))/SR
    crack=rng.normal(size=len(tt))*np.exp(-tt*95)*.012
    dry[k:k+len(tt)]+=crack
# Stereo circular room reflection with a smooth wrap; not a musical pitch bed.
stereo=[]
for channel in range(2):
    wet=dry*.44
    for ms,amp in [(76,.24),(139,.17),(226,.20),(370,.11),(580,.09),(910,.055),(1380,.027)]:
        wet+=np.roll(dry,int((ms+channel*17)*SR/1000))*amp
    wet+=band(180,950)*.005
    stereo.append(wet)
a=np.array(stereo).T
a*=.52/max(np.max(np.abs(a)),.001)
with wave.open(str(out/'hall-ambience.wav'),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes())
