"""GR4J rainfall-runoff model (Perrin et al. 2003) for the Citarum at Nanjung (1,675 km2)."""
import numpy as np, pandas as pd
AREA_KM2=1675.0; MM_TO_M3S=AREA_KM2/86.4
def oudin_pet(index,tmean,lat_deg=-6.99):
    """Potential evaporation in mm/day from air temperature and top-of-atmosphere radiation (Oudin et al. 2005)."""
    J=index.dayofyear.values; phi=np.radians(lat_deg)
    dr=1+0.033*np.cos(2*np.pi*J/365); de=0.409*np.sin(2*np.pi*J/365-1.39); ws=np.arccos(-np.tan(phi)*np.tan(de))
    ra=24*60/np.pi*0.0820*dr*(ws*np.sin(phi)*np.sin(de)+np.cos(phi)*np.cos(de)*np.sin(ws))
    return np.maximum(0,ra/2.45*(np.asarray(tmean)+5)/100)
def gr4j(P,E,x1,x2,x3,x4):
    """Daily streamflow in mm. x1 soil store, x2 groundwater exchange, x3 routing store, x4 unit-hydrograph time (days)."""
    s1=lambda t: 0. if t<=0 else min(1.,(t/x4)**2.5)
    s2=lambda t: 0. if t<=0 else (0.5*(t/x4)**2.5 if t<=x4 else (1-0.5*(2-t/x4)**2.5 if t<2*x4 else 1.))
    n=int(np.ceil(2*x4))+1
    u1=[s1(j)-s1(j-1) for j in range(1,n+1)]; u2=[s2(j)-s2(j-1) for j in range(1,n+1)]
    q1=[0.]*n; q2=[0.]*n; S=0.5*x1; R=0.3*x3; out=np.empty(len(P))
    for i,(p,e) in enumerate(zip(P,E)):
        if p>=e:
            pn=p-e; t=np.tanh(min(pn/x1,13)); ps=x1*(1-(S/x1)**2)*t/(1+S/x1*t); S+=ps
        else:
            pn=ps=0.; t=np.tanh(min((e-p)/x1,13)); S-=S*(2-S/x1)*t/(1+(1-S/x1)*t)
        pc=S*(1-(1+(4*S/(9*x1))**4)**-0.25); S-=pc; pr=pc+pn-ps
        for k in range(n-1):
            q1[k]=q1[k+1]+u1[k]*pr*0.9; q2[k]=q2[k+1]+u2[k]*pr*0.1
        q1[-1]=u1[-1]*pr*0.9; q2[-1]=u2[-1]*pr*0.1
        F=x2*(R/x3)**3.5; R=max(0.,R+q1[0]+F); qr=R*(1-(1+(R/x3)**4)**-0.25); R-=qr
        out[i]=qr+max(0.,q2[0]+F)
    return out
def kge(o,s):
    return 1-np.sqrt((np.corrcoef(o,s)[0,1]-1)**2+(s.std()/o.std()-1)**2+(s.mean()/o.mean()-1)**2)
