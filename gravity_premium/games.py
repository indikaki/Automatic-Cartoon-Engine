"""Seeded simulations. Frames sample a single match, including its replay."""
import random
from cmath import rect,phase
from math import pi,cos,sin,tau

modes=['country','knockout','escape','battle','maze','tower','gravity','lava','brick','domino','fallingblocks','beatbounce','supercar_gp','coastal_gt','bike_gp','lorry_rumble','bus_battle','van_sprint','animal_stampede','rocket_rally']
titles=['COUNTRY GP','LAST BALL STANDING','RING ESCAPE','RED VS BLUE','MAZE DASH','TOWER BREAK','BLACK HOLE','LAVA RISING','BRICK BREAKER','DOMINO CRUSH','BRICK BATTLE','BEAT BOUNCE','SUPERCAR GRAND PRIX','COASTAL GT','SUPERBIKE GRAND PRIX','GIANT LORRY RUMBLE','DOUBLE DECKER BUS RACE','VAN CITY SPRINT','WILD ANIMAL DASH','ROCKET RALLY']
rules=['FIRST ACROSS THE LINE WINS','AVOID THE RED ARC','FIRST THROUGH THE GAP WINS','SCORE IN THE OTHER TEAM’S GOAL','FIRST TO THE STAR WINS','BREAK THE MOST BLOCKS','LAST ONE OUTSIDE WINS','STAY ABOVE THE LAVA','SMASH THE MOST BRICKS','CLEAR THE MOST BLOCKS','CLEAR ROWS TO WIN','BOUNCE TO THE BEAT','WIN THE CITY CIRCUIT','WIN THE COASTAL GT RACE','WIN THE SUPERBIKE GP','WIN THE GIANT LORRY RUMBLE','WIN THE DOUBLE DECKER BUS RACE','WIN THE VAN CITY SPRINT','WIN THE WILD ANIMAL DASH','WIN THE ROCKET RALLY']

def batch(seed):
    return random.Random(seed).sample(modes,3)

def maze(r):
    # Two independent runners navigate a common carved maze.
    start=4+9j
    graph={start:[]}
    stack=[start]
    while stack:
        z=stack[-1]
        choices=[a for a in (z+1,z-1,z+1j,z-1j) if 0<=a.real<9 and 0<=a.imag<10 and a not in graph]
        if not choices:
            stack.pop()
            continue
        q=r.choice(choices)
        graph[z].append(q)
        graph[q]=[z]
        stack.append(q)
    def center(z):return (z-4-4.5j)*98
    paths=[]
    for z in (0j,8+0j):
        path=[z]
        while z!=start:
            z=graph[z][0]
            path.append(z)
        paths.append(path)
    if min(map(len,paths))<18 or abs(len(paths[0])-len(paths[1]))>6:return
    speeds=[r.uniform(1.6,2.4) for _ in paths]
    data=[];hits=[]
    for k in range(6000):
        p={}
        for i,path in enumerate(paths):
            u=k*speeds[i]/120
            j=int(u)
            if j>=len(path)-1:
                p[i]=center(start)
                data.append(p)
                return data,[(k/120,i,p[i])],hits,i,graph
            if j and u-j<speeds[i]/120:hits.append((k/120,center(path[j]),0))
            p[i]=center(path[j]+(u-j)*(path[j+1]-path[j]))
        data.append(p)

def fallingblocks(r):
    shapes=[[(0,0),(1,0),(2,0),(3,0)],[(0,0),(1,0),(0,1),(1,1)],[(0,0),(1,0),(2,0),(1,1)],[(0,0),(0,1),(1,1),(2,1)],[(1,0),(2,0),(0,1),(1,1)]]
    boards=[{},{}]; scores=[0,0]; data=[]; states=[]; hits=[]
    p={0:-240+0j,1:240+0j}
    for i in range(2):
        for y in range(16,20):
            gap=r.randrange(0,7)
            for x in range(10):
                if not gap<=x<gap+4:boards[i][x,y]=r.randrange(6)
    for turn in range(24):
        pieces=[]
        for i,b in enumerate(boards):
            options=[]
            for c,shape in enumerate(shapes):
                for x in range(11-max(a for a,b in shape)-1):
                    y=-2
                    def fits(y):return all(y+dy<20 and (x+dx,y+dy) not in b for dx,dy in shape)
                    while fits(y+1):y+=1
                    if y<0:continue
                    cells=[(x+dx,y+dy,c) for dx,dy in shape]
                    q=set(b)|{(a,b) for a,b,c in cells}
                    lines=sum(all((a,j) in q for a in range(10)) for j in range(20))
                    options.append((lines*100+y+r.random()*5,c,x,y,shape))
            if not options:return
            _,c,x,y,shape=max(options)
            pieces.append((c,x,y,shape))
        for k in range(90):
            falling=[]
            for c,x,y,shape in pieces:
                yy=round(-2+(y+2)*min(1,k/75))
                falling.append(tuple((x+dx,yy+dy,c) for dx,dy in shape))
            states.append((tuple(scores),tuple(tuple((x,y,c) for (x,y),c in b.items()) for b in boards),tuple(falling)))
            data.append(p.copy())
        for i,(c,x,y,shape) in enumerate(pieces):
            b=boards[i]
            for dx,dy in shape:b[x+dx,y+dy]=c
            full=[j for j in range(20) if all((a,j) in b for a in range(10))]
            scores[i]+=4+100*len(full)
            boards[i]={(a,j+sum(f>j for f in full)):v for (a,j),v in b.items() if j not in full}
            hits.append((len(data)/120,p[i],int(bool(full))))
    if scores[0]==scores[1]:return
    w=int(scores[1]>scores[0])
    states[-1]=(tuple(scores),tuple(tuple((x,y,c) for (x,y),c in b.items()) for b in boards),((),()))
    return data,[( (len(data)-1)/120,w,p[w])],hits,w,states

def simulate(mode,seed):
    r=random.Random(seed)
    if mode==4:return maze(r)
    if mode==10:return fallingblocks(r)
    race=mode==0
    radius=40 if race else 50
    p={i:rect(274,i*pi/3+r.uniform(-.1,.1)) for i in range(6)}
    if race:p={i:145*(i-2.5)+0j for i in range(6)}
    if mode==3:p={0:-260+0j,1:260+0j}
    v={i:rect(r.uniform(390,580),r.random()*tau) if not race else r.uniform(-130,130)+100j for i in p}
    pegs=[complex(x+r.uniform(-25,25),340+390*j+r.uniform(-50,50)) for j in range(15) for x in ([-330,-110,110,330] if j%2 else [-240,0,240])] if race else []
    bricks={complex(x,y) for x in (-90,0,90) for y in range(-140,141,70)} if mode in (5,8,9) else set()
    if mode==8:bricks={complex(x,y) for x in range(-180,181,90) for y in (-105,-35,35,105)}
    if mode==9:bricks={rect(180,j*tau/12) for j in range(12)}
    score=[0]*6
    data=[];events=[];hits=[];states=[]
    for k in range(120*32):
        t=k/120
        data.append(p.copy())
        states.append((tuple(score),tuple(bricks)))
        for i in list(p):
            if race:v[i]=v[i]*.994+5j
            if mode==6:v[i]-=p[i]*.005
            if mode==7:v[i]+=.12j
            p[i]+=v[i]/120
            for j in list(p):
                if j>=i:continue
                d=p[i]-p[j]
                if 0<abs(d)<2*radius:
                    n=d/abs(d)
                    rel=((v[i]-v[j])*n.conjugate()).real
                    p[i]+=n*(radius-abs(d)/2)
                    p[j]-=n*(radius-abs(d)/2)
                    if rel<0:
                        v[i]-=.96*rel*n
                        v[j]+=.96*rel*n
                        hits.append((t,p[i]-radius*n,0))
            if race:
                if abs(p[i].real)>408:
                    p[i]=complex(408 if p[i].real>0 else -408,p[i].imag)
                    v[i]=-v[i].conjugate()
                for z in pegs:
                    d=p[i]-z
                    if 0<abs(d)<73:
                        n=d/abs(d)
                        p[i]=z+n*73
                        u=(v[i]*n.conjugate()).real
                        if u<0:
                            v[i]-=1.6*u*n
                            hits.append((t,z,0))
                if p[i].imag>=5960:
                    data[-1]=p.copy()
                    return data,[(t,i,p[i])],hits,i,pegs
                continue
            if mode in (5,8,9):
                for z in sorted(bricks,key=lambda a:(a.real,a.imag)):
                    d=p[i]-z
                    n=d-complex(max(-38,min(38,d.real)),max(-27,min(27,d.imag)))
                    if 0<abs(n)<50:
                        n/=abs(n)
                        v[i]-=2*min(0,(v[i]*n.conjugate()).real)*n
                        bricks.remove(z)
                        score[i]+=1
                        hits.append((t,z,1))
                        break
            a=phase(p[i])
            rim=350 if mode==2 else 396
            if abs(p[i])>=rim:
                n=rect(1,a)
                p[i]=rim*n
                if mode==2 and cos(a-gate(t))>cos(.27):
                    data[-1]=p.copy()
                    return data,[(t,i,p[i])],hits,i,states
                if mode==3 and (-1)**i*cos(a)>.91:
                    score[i]+=1
                    hits.append((t,p[i],1))
                    p[i]=(-1)**i*(-220+0j)
                    v[i]=rect(490,r.random()*tau)
                else:
                    v[i]-=1.92*max(0,(v[i]*n.conjugate()).real)*n
                    hits.append((t,n*440,0))
                    if mode==1 and cos(a-gate(t))>cos(.52):
                        events.append((t,i,p.pop(i)))
            if mode==6 and abs(p[i])<48+15*t:
                events.append((t,i,p.pop(i)))
            if mode==7 and p[i].imag+50>lava(t):
                events.append((t,i,p.pop(i)))
            if len(p)==1:
                data[-1]=p.copy()
                return data,events,hits,next(iter(p)),states
            if i in p:v[i]*=max(330,min(710,abs(v[i])))/max(.01,abs(v[i]))
        if (mode==3 and t>=15) or (mode in (5,8,9) and (not bricks or t>=18)):
            w=score.index(max(score))
            if score.count(score[w])>1 or sum(score)<(4 if mode==3 else 11):return
            states[-1]=(tuple(score),tuple(bricks))
            return data,[(t,w,p[w])],hits,w,states

def lava(t):return 520-39*t+24*sin(t*1.7)
def gate(t):return t*1.55+.037*t*t

def match(mode,seed):
    r=random.Random(seed)
    for _ in range(400):
        s=r.getrandbits(52)
        result=simulate(mode,s)
        if not result:continue
        data,events,hits,w,extras=result
        last=events[-1][0]
        if last<6 or last>28:continue
        if mode in (1,6,7):
            times=[0]+[a for a,i,z in events]
            if min(b-a for a,b in zip(times,times[1:]))<last*.032:continue
        if mode==0 and sorted(z.imag for z in data[-1].values())[-2]<5420:continue
        if mode in (5,8,9) and not any(t>last-2 and j for t,z,j in hits):continue
        return result
    raise RuntimeError((mode,seed,'no suitable heat'))
