import re,json,glob,sys
s=open(glob.glob(sys.argv[1]+'/node_modules/@svg-maps/india/*.js')[0]).read()
def parse(d):
    t=re.findall(r'[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?',d);i=0;x=y=0;subs=[];c=None
    while i<len(t):
        if t[i].isalpha(): c=t[i];i+=1
        if c in'zZ': x,y=subs[-1][0];continue
        if c in 'mMlL':
            a,b=float(t[i]),float(t[i+1]);i+=2
            x,y=(x+a,y+b) if c.islower() else (a,b)
            if c in'mM': subs.append([(x,y)]); c='l' if c=='m' else 'L'
            else: subs[-1].append((x,y))
        elif c in'hH': x=x+float(t[i]) if c=='h' else float(t[i]);i+=1;subs[-1].append((x,y))
        elif c in'vV': y=y+float(t[i]) if c=='v' else float(t[i]);i+=1;subs[-1].append((x,y))
        else: raise Exception(c)
    return subs
def area(p): return abs(sum(p[i][0]*p[i-1][1]-p[i-1][0]*p[i][1] for i in range(len(p))))/2
P={}
for k,i in(('ap','ap'),('ts','tg')):
    d=re.search(r'"id":"%s","path":"([^"]+)"'%i,s)
    P[k]=[q for q in parse(d[1]) if area(q)>8]
def bb(q): xs=[p[0] for s in q for p in s];ys=[p[1] for s in q for p in s];return min(xs),max(xs),min(ys),max(ys)
T=bb(P['ts']);A=bb(P['ap']);print(T,A,[len(q) for q in P['ap']])
kx=(A[1]-A[0])/(84.77-76.76);ky=(A[3]-A[2])/(19.16-12.62);print('scale check',kx,ky,(T[1]-T[0])/(81.33-77.24),(T[3]-T[2])/(19.92-15.84))
cx=(min(T[0],A[0])+max(T[1],A[1]))/2;cy=(min(T[2],A[2])+max(T[3],A[3]))/2;S=4.6/(max(T[1],A[1])-min(T[0],A[0]))
f=lambda p:((p[0]-cx)*S,-(p[1]-cy)*S)
json.dump({k:[[f(p) for p in s] for s in v] for k,v in P.items()},open('map.json','w'))
C={'vja':(80.648,16.506),'hyd':(78.487,17.385),'viz':(83.218,17.687)}
print({n:f((A[0]+(lo-76.76)*kx,A[2]+(19.16-la)*ky)) for n,(lo,la) in C.items()})
