from games import *
import time
from cars import smoke_test
smoke_test()
for mode in range(len(modes)):
 t=time.time()
 if modes[mode] in ('supercar_gp','coastal_gt','bike_gp','lorry_rumble','bus_battle','van_sprint','animal_stampede','rocket_rally'):
  from cars import validate
  assert validate(modes[mode])
  print(mode,modes[mode],'renderer validation',time.time()-t,flush=True)
  continue
 if modes[mode]=='beatbounce':
  from beatbounce import validate_seed
  for seed in range(10): assert validate_seed(seed)
  print(mode,'beatbounce physics validation',time.time()-t,flush=True)
  continue
 for seed in range(10):
  d,e,h,w,a=match(mode,seed)
  assert w in d[-1]
  if mode in (1,6,7):assert len(e)==5 and len(d[-1])==1
  if mode in (3,5,8,9):assert a[-1][0][w]==max(a[-1][0])
 print(mode,time.time()-t,flush=True)
for seed in range(1000):
 assert len(set(batch(seed)))==3
