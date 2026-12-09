"""Exact rational completion of squares for quadratic polynomials."""
from fractions import Fraction

def certificate(goal,n):
    if any(sum(p)>2 for p in goal): return None
    zero=(0,)*n
    def unit(i):
        return tuple(int(j==i) for j in range(n))
    units=[unit(i) for i in range(n)]
    # Homogeneous matrix with an extra constant coordinate.
    A=[[Fraction(0) for _ in range(n+1)] for _ in range(n+1)]
    A[n][n]=goal.get(zero,Fraction(0))
    for i,u in enumerate(units):
        A[i][n]=A[n][i]=goal.get(u,Fraction(0))/2
        for j,v in enumerate(units):
            p=tuple(a+b for a,b in zip(u,v))
            A[i][j]=goal.get(p,Fraction(0))/(1 if i==j else 2)
    terms=[]
    for k in range(n+1):
        d=A[k][k]
        if d<0: return None
        if d==0:
            if any(A[k][j] for j in range(k+1,n+1)): return None
            continue
        v=[Fraction(0)]*k+[Fraction(1)]+[A[k][j]/d for j in range(k+1,n+1)]
        terms.append({"weight":str(d),"square":[{"powers":list(units[i] if i<n else zero),"coefficient":str(c)} for i,c in enumerate(v) if c]})
        for i in range(k+1,n+1):
            for j in range(k+1,n+1):
                A[i][j]-=d*v[i]*v[j]
    return terms
