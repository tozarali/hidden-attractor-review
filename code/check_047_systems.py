import numpy as np, json
rng=np.random.default_rng(1)
S={
1:(lambda x,y,z:(y,z,-x-0.6*y-2*z+z*z-0.4*x*y),(0,0,0)),
2:(lambda x,y,z:(y,z,-0.5*x-y-0.55*z-1.2*z*z-x*z-y*z),(0,0,0)),
3:(lambda x,y,z:(y,z,-3.4*x-y-4*z+y*y+x*y),(0,0,0)),
4:(lambda x,y,z:(y,z,-x-1.7*z+y*y+0.6*x*y-1),(-1,0,0)),
5:(lambda x,y,z:(y,z,-x-z-z*z+0.4*x*y-2.7),(-2.7,0,0)),
6:(lambda x,y,z:(y,z,-x-2.9*z*z+x*y+1.1*x*z-1),(-1,0,0)),
7:(lambda x,y,z:(y,-x+y*z,-2*z-8*x*y+x*z-1),(0,0,-0.5)),
8:(lambda x,y,z:(y,-x+y*z,-z-0.7*x*x+y*y-0.1),(0,0,-0.1)),
9:(lambda x,y,z:(y,-x+y*z,2*x-2*z+y*y-0.3),(0,0,-0.15)),
10:(lambda x,y,z:(y,-x+y*z,x-0.3*y-2*z+x*z-0.1),(0,0,-0.05)),
11:(lambda x,y,z:(y,-x+y*z,-y-12*z+x*x+9*x*z-1),(0,0,-1/12)),
12:(lambda x,y,z:(y,-x+y*z,-66*z+y*y+35*x*z-1),(0,0,-1/66)),
13:(lambda x,y,z:(y,-x+y*z,-4.9*z+0.4*y*y+x*y-1),(0,0,-1/4.9)),
14:(lambda x,y,z:(z,x+z,-y-3*z*z+x*y+y*z-0.7),(0,-0.7,0)),
15:(lambda x,y,z:(-z,x-z,0.9*y+0.2*x*x+x*z+y*z+1),(0,-1/0.9,0)),
16:(lambda x,y,z:(-z,-x+z,-7*y-1.4*z+x*x+x*z-y*z),(0,0,0)),
17:(lambda x,y,z:(z,x-y,-3.1*x-0.3*x*z+0.2*y*z+0.57),(0.57/3.1,0.57/3.1,0)),
18:(lambda x,y,z:(z,-y+z,-2.1*x-0.1*z-y*y+0.11*x*z+0.5*y*z),(0,0,0)),
19:(lambda x,y,z:(z,-y+z,-x-2*x*y+1.7*x*z-0.3),(-0.3,0,0)),
20:(lambda x,y,z:(z,-y-z,-11*x+2*y-2*y*y-z*z-y*z),(0,0,0)),
21:(lambda x,y,z:(z,-y-z,-7.1*x+y-2*y*y+x*z-y*z),(0,0,0)),
22:(lambda x,y,z:(z,-y-z,-6*x-2*y*y+x*z-y*z-0.9),(-0.15,0,0)),
23:(lambda x,y,z:(-z,-y-z,4*x-0.2*z*z+x*y-2),(0.5,0,0)),
}
def F(f,p): return np.array(f(*p),float)
def Jn(f,p,h=1e-6):
    J=np.zeros((3,3))
    for k in range(3):
        d=np.zeros(3); d[k]=h; J[:,k]=(F(f,p+d)-F(f,p-d))/(2*h)
    return J
out=[]
for n,(f,eq) in S.items():
    eq=np.array(eq,float); res=np.abs(F(f,eq)).max()
    ev=np.linalg.eigvals(Jn(f,eq))
    found=[]
    for _ in range(1500):
        p=rng.uniform(-6,6,3)
        for it in range(60):
            try: dp=np.linalg.solve(Jn(f,p),-F(f,p))
            except np.linalg.LinAlgError: break
            p=p+dp
            if np.abs(p).max()>1e6: break
        if np.abs(F(f,p)).max()<1e-9 and np.abs(p).max()<1e3:
            if not any(np.allclose(p,q,atol=1e-6) for q in found): found.append(p)
    out.append(dict(system='SEa%d'%n,listed_eq=eq.tolist(),residual=float(res),eig=[complex(round(e.real,4),round(e.imag,4)).__str__() for e in ev],max_re=float(max(e.real for e in ev)),
        n_real_equilibria_found=len(found),other=[q.round(4).tolist() for q in found if not np.allclose(q,eq,atol=1e-6)]))
    print(out[-1]['system'],'res %.1e'%res,'max Re %.4f'%out[-1]['max_re'],'n_eq',len(found),out[-1]['other'])
json.dump(out,open('/tmp/e47/result.json','w'),indent=1)
