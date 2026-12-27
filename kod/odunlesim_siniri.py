"""Bölüm 4.5: ödünleşim sınırının n = 2-40 için sayımla denetimi (H3c).
Çalıştırma: python3 odunlesim_siniri.py  (yalnızca Python 3, ek paket yok)"""
def els(n):
    m=n-1
    return {'e':lambda i,j:(i,j),'r1':lambda i,j:(j,m-i),'r2':lambda i,j:(m-i,m-j),'r3':lambda i,j:(m-j,i),
            'v':lambda i,j:(i,m-j),'h':lambda i,j:(m-i,j),'d':lambda i,j:(j,i),'a':lambda i,j:(m-j,m-i)}
G={'C1':['e'],'C2':['e','r2'],'D1':['e','v'],"D1'":['e','d'],'D2':['e','r2','v','h'],"D2'":['e','r2','d','a'],
   'C4':['e','r1','r2','r3'],'D4':['e','r1','r2','r3','v','h','d','a']}
def analiz(n,g):
    E=els(n); gs=[E[x] for x in G[g]]
    hucre=[(i,j) for i in range(n) for j in range(n)]
    gor=set(); yor=0
    for c in hucre:
        if c in gor: continue
        yor+=1; gor|={f(*c) for f in gs}
    sabit=max((sum(1 for c in hucre if f(*c)==c) for x,f in zip(G[g],gs) if x!='e'),default=0)
    dog={('R',i):frozenset((i,j) for j in range(n)) for i in range(n)}
    dog.update({('S',j):frozenset((i,j) for i in range(n)) for j in range(n)})
    ters={v:k for k,v in dog.items()}; gl=set(); orb=[]
    for k,L in dog.items():
        if k in gl: continue
        o={ters[frozenset(f(*c) for c in L)] for f in gs}; gl|=o; orb.append(o)
    r=len(orb)
    rz=sum(1 for o in orb if any(t=='R' for t,_ in o)); U_sat=n*r-rz*(r-rz)
    rz=sum(1 for o in orb if {t for t,_ in o}=={'R'}); rs=sum(1 for o in orb if {t for t,_ in o}=={'S'})
    for o in orb:
        if {t for t,_ in o}=={'R','S'}:
            if rz<=rs: rz+=1
            else: rs+=1
    return yor,sabit,U_sat,n*r-rz*rs
ihlal=[]; sonuc={'satir':{}, 'dengeli':{}}
for n in range(2,41):
    for g in G:
        yor,sabit,Us,Ub=analiz(n,g); o=len(G[g]); KA=2*yor+4*n+8
        for kural,U in (('satir',Us),('dengeli',Ub)):
            od = KA < 2*U+2*n+8
            sonuc[kural].setdefault(n,[]).append((g,od))
            if g!='C1':
                if sabit>n: ihlal.append(('sabit nokta',n,g))
                if n>2*o*o/(o-1) and not od: ihlal.append(('sınır',n,g,kural))
print('ihlal:',ihlal)
for kural in sonuc:
    tam=[n for n,v in sonuc[kural].items() if all(od for g,od in v if g!='C1')]
    n0=min(n for n in tam if all(m in tam for m in range(n,41)))
    print(kural,': birim grup dışındaki bütün gruplarda ödünleşim n =',n0,'-40')
