"""Eigenes Stereo-Sounddesign aus Oszillatoren, Rauschen und berechneten Raumreflexionen."""
import numpy as np, wave, os
from pathlib import Path
os.chdir(Path(__file__).absolute().parent)
rng=np.random.default_rng(5353)
sr=48000
pi=np.pi

def add(start,x,pan=0):
    a=round(start*sr);b=min(a+len(x),len(buf))
    if b>a:buf[a:b]+=x[:b-a,None]*np.sqrt([1-pan,1+pan])
def axis(d):return np.arange(int(sr*d))/sr
def env(t,atk,release):
    return (1-np.exp(-t/atk))*np.exp(-t/release)*np.clip((t[-1]-t)/.014,0,1)
def noise(n,f1,f2):
    fr=np.fft.rfftfreq(n,1/sr)
    band=(1-np.exp(-(fr/f1)**4))*np.exp(-(fr/f2)**2)
    a=np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*band,n)
    return a/np.std(a)
def thud(when,p,amp,tail):
    t=axis(1.7)
    phase=2*pi*(p*t+2.7*(1-np.exp(-t/.024)))
    add(when,amp*(np.sin(phase)+.35*np.sin(phase*2)+.16*np.cos(phase*3))*env(t,.003,tail))
    add(when,amp*.17*noise(len(t),96,910)*env(t,.001,.031))
def tone(when,p,amp,attack,tail,pan=0):
    t=axis(3.35)
    add(when,amp*np.sin(2*pi*p*t)*env(t,attack,tail),pan)
def wind(when,d,amp,f1,f2,pan):
    t=axis(d);s=t/d
    x=noise(len(t),f1,f2)*np.sin(pi*s)**2*amp
    add(when,x*np.cos(.5*pi*s),-pan);add(when,x*np.sin(.5*pi*s),pan)
def metal(when,amp,pan):
    t=axis(.83)
    x=noise(len(t),1100,9900)*env(t,.0002,.005)*1.3
    for i,f in enumerate((364,810,1193,1981,3214,4171,6942)):
        x+=np.sin(2*pi*f*t)*env(t,.0003,.23/(1+i*.7))/(1+i*.53)
    add(when,x*amp,pan)
def make(kids):
    global buf
    seconds=3.2 if kids else 5.2
    buf=np.zeros((round(sr*seconds),2))
    if not kids:
        wind(0,1.8,.028,65,620,.7)
        for f in [55,110,164.81,220.3]:
            tone(.018,f,.067,.25,.6)
        for at in [.37,1.11]:
            thud(at,55,.52,.094);thud(at+.138,66,.31,.073)
            tone(at,937,.053,.001,.049,.4*(at-.73))
            tone(at,1874,.012,.002,.025)
        t=axis(.58)
        add(1.264,.038*np.sin(2*pi*932.33*t)*np.minimum(np.clip(t/.013,0,1),np.clip((t[-1]-t)/.05,0,1)))
        metal(1.832,.21,-.5);metal(2.03,.095,-.4)
        t=axis(.615)
        add(2.056,.107*np.sin(2*pi*(560*t-361*t*t))*np.sin(pi*t/.615)**1.4,-.54)
        wind(1.994,.63,.043,310,1910,-.55)
        thud(2.61,93,.31,.092);metal(2.602,.27,-.55);metal(2.74,.083,-.28)
        wind(2.49,.62,.082,94,1520,.9)
        thud(2.96,48.999,.75,.48)
        metal(2.96,.21,-.27);wind(2.926,.33,.043,600,6800,.55)
        for i,p in enumerate([98,146.83,195.998,246.94,293.665,440.0,587.33]):
            pan=.62*(-1)**i
            tone(2.96+.015*i,p,.27/(1+.53*i),.029,.77,pan)
            tone(2.98+.015*i,p*1.003,.13/(1+.57*i),.034,.89,-pan)
        wind(3.02,1.6,.006,800,5400,.82)
        tone(3.32,1174.66,.034,.004,.40,.48);tone(3.4,880.0,.03,.004,.43,.69)
        for a,p,v in [(3.211,3600,.017),(3.349,2662,.021),(3.468,1798,.011)]:tone(a,p,v,.001,.122,-.43)
    else:
        for i,f in enumerate([293.665,369.99,440,587.33,659.26,739.99,880.0]):
            pan=(i-3)/5
            w=.095+.073*i
            tone(w,f,.26,.004,.113,pan);tone(w,f*2.997,.035,.002,.075,pan)
            tone(w,f/2,.116,.006,.173,-pan)
        wind(.44,.55,.033,300,3300,.8)
        thud(.88,73.42,.34,.142)
        for i,f in enumerate([146.83,220,293.66,369.99,440,587.33,880]):
            tone(.9+i*.013,f,.219/(1+i*.32),.004,.49,(i-3)/6)
            tone(.9+i*.013,f*2,.071/(1+i*.45),.004,.43,(3-i)/5)
        for i,f in enumerate([1174.66,1479.98,1760]):
            tone(1.02+i*.118,f,.067,.001,.224,.52-i*.44)
            tone(1.02+i*.118,2.01*f,.011,.002,.21)
    # A short early reflection and independent, exponentially decaying stereo tails.
    for ch in range(2):
        dry=buf[:,ch].copy()
        t=axis(1.7)
        ir=noise(len(t),180,8800)*np.exp(-t/.286)*np.clip((t-.026)/.22,0,1)
        ir=.139*ir/(ir@ir)**.5
        ir[round(sr*(.041+.01*ch))]+=.074
        ir[round(sr*(.135-.037*ch))]+=.061
        n=524288
        buf[:,ch]+=np.fft.irfft(np.fft.rfft(dry,n)*np.fft.rfft(ir,n),n)[:len(buf)]
    buf=np.tanh(buf*1.14)*.82
    buf*=np.clip((seconds-np.arange(len(buf))/sr)/.39,0,1)[:,None]**1.5
    with wave.open(('kids' if kids else 'dadflix')+'.wav','wb') as w:
        w.setparams((2,2,sr,0,'NONE','NONE'))
        w.writeframes((buf*32767).astype('<i2').tobytes())
for mode in (False,True):make(mode)
