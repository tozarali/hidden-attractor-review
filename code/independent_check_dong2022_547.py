import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
a,b,c,d=35,3,35,10
x,y,z=sp.symbols('x y z')
F=[a*(y-x), c*x-x*z, x*y-b*z-d]
sols=sp.solve(F,[x,y,z],dict=True)
J=sp.Matrix(F).jacobian([x,y,z])
for s in sols:
    ev=[complex(e) for e in J.subs(s).evalf().eigenvals(multiple=True)]
    print({k:float(v) for k,v in s.items()}, np.round(ev,4))
# shift check
Z=sp.symbols('Z')
G=[e.subs(z,Z-sp.Rational(d,b)) for e in F]
print([sp.expand(g) for g in G])
def f(t,u): X,Y,W=u; return [a*(Y-X), c*X-X*W, X*Y-b*W-d]
# from near E0 along unstable eigvec
Jn=np.array(J.subs({x:0,y:0,z:-sp.Rational(10,3)}),dtype=float)
w,V=np.linalg.eig(Jn); v=np.real(V[:,np.argmax(np.real(w))])
E0=np.array([0,0,-10/3])
def run(u0,T=300):
    s=solve_ivp(f,[0,T],u0,rtol=1e-10,atol=1e-12,dense_output=True,method='DOP853')
    tt=np.linspace(150,T,20000); U=s.sol(tt)
    return U
for sgn in [1,-1]:
  for eps in [1e-4,1e-8]:
    U=run(E0+sgn*eps*v)
    print(sgn,eps,'x range',U[0].min().round(2),U[0].max().round(2),'sign changes',np.sum(np.diff(np.sign(U[0]))!=0))
U=run([1,1,1]); print('paper IC x range',U[0].min().round(2),U[0].max().round(2),np.sum(np.diff(np.sign(U[0]))!=0))
# MLE from paper IC via Benettin
def mle(u0,T=400,dt=0.01,d0=1e-8):
    u=np.array(u0,float); p=u+np.array([d0,0,0]); s=0; n=0
    t=0
    while t<T:
        r1=solve_ivp(f,[0,1],u,rtol=1e-10,atol=1e-12,method='DOP853').y[:,-1]
        r2=solve_ivp(f,[0,1],p,rtol=1e-10,atol=1e-12,method='DOP853').y[:,-1]
        dd=np.linalg.norm(r2-r1)
        if t>=50: s+=np.log(dd/d0); n+=1
        u=r1; p=r1+(r2-r1)*d0/dd; t+=1
    return s/n
print('MLE from E0+:',mle(E0+1e-6*v,T=300))
