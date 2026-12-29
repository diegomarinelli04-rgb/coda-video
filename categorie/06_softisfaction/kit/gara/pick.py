"""prova tante gare sulla stessa pista e sceglie la piu combattuta"""
import re,subprocess,sys
def best(n=160,gate=3.2,tmin=9.5,tmax=20):
    R=[];bad={}
    for s in range(1,n+1):
        o=subprocess.run(f'./sim {s} {gate}',shell=True,capture_output=True,text=True).stdout.strip();m=re.match(r'(\d+) vince (\d) t=([\d.]+) arrivi(.*) sorpassi (\d+) frames (\d+)',o)
        if not m: bad[' '.join(o.split()[1:4])]=bad.get(' '.join(o.split()[1:4]),0)+1;continue
        a=[float(x.split(':')[1]) for x in m[4].split()];t=float(m[3])
        if t<tmin or t>tmax: continue
        g=[a[i+1]-a[i] for i in range(len(a)-1)];sc=int(m[5])*1.0-min(3,g[0] if g else 4)*1.6-(3-len(a))*2.2-(min(4,g[1]) if len(g)>1 else 4)*.5-abs(t-gate-14)*.12
        R.append((sc,int(m[1]),int(m[2]),t,a,int(m[5]),int(m[6])))
    R.sort(reverse=True);return R,sorted(bad.items(),key=lambda x:-x[1])[:4]
if __name__=='__main__':
    r,b=best();print(len(r),b);[print(x) for x in r[:5]]
