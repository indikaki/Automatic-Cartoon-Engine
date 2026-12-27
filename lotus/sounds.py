import numpy as np,wave
R=48000
rng=np.random.default_rng(38)
t=np.arange(10*R)/R
def noise(n):
 return np.convolve(rng.normal(size=len(t)),np.ones(n)/np.sqrt(n),'same')
a=noise(80)*.013+noise(8)*.004
for x in [.86,1.04,1.39,3.85,4.08,4.2,5.15,7.91,8.13]:
 d=rng.uniform(.09,.23)
 u=np.clip((t-x)/d,0,1)
 f=rng.uniform(2050,3100)
 a+=.088*np.sin(np.pi*u)**2*np.sin(2*np.pi*d*(f*u+380*u*u+94*np.sin(5*u)))
for x,v in [(1.85,.6),(3.1,.95),(5.68,.78),(6.93,1.25)]:
 u=np.maximum(0,t-x)
 a+=v*(1-np.exp(-48*u))*np.exp(-6*u)*(.16*noise(24)+.08*noise(5)+.05*noise(160))
 for j in range(45):
  start=int((x+rng.exponential(.16))*R)
  b=np.arange(3600)/R
  a[start:start+len(b)]+=v*.046*np.sin(6.283*rng.uniform(280,2100)*b*(1+4*b))*np.exp(-55*b)
with wave.open('lake.wav','wb') as w:
 w.setparams((1,2,R,0,'NONE',''))
 w.writeframes((np.clip(a,-1,1)*np.clip(np.minimum(t,10-t)*3,0,1)*32000).astype('<i2').tobytes())
