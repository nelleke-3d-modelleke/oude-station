import numpy as np,json
from scipy.optimize import least_squares
P={}; names=[]; x0=[]
def par(n,v): names.append(n); x0.append(v)
for n,v in dict(o1=.75,o2=.95,o3=1.6,o4=1.8,o5=2.35,o6=2.5,o7=3.05,o8=3.25, C=8.5, r1=.1,r2=.65,r3=.85,r4=2.1,r5=2.3,r6=2.9, w1=3.7,w2=4.2,w3=4.4,w4=4.9,w5=5.1,w6=6.6,w7=6.8,w8=7.3,w9=7.5,w10=8.0,w11=8.4, p=1.0,
  z1=.3,z2=.75,z3=.95,z4=3.3,z5=3.5,z6=4.1,z7=4.25,z8=4.9,
  q=2.0,hx=9.0,h1=.3,h2=1.7,h3=2.0,h4=3.3,h5=3.6,h6=4.9,h7=5.2,h8=5.2, hc=.15, u1=.4,u2=.9,u3=1.1,u4=3.9,u5=4.2,u6=4.8,u7=5.0,u8=8.0).items(): par(n,v)
for n,v in dict(D=11.5,t1=.7,t2=.9,t3=1.9,t4=2.15,t5=3.9,t6=4.1,t7=5.0,zr=11,zg=10.5,ze=8.3,ov=.6,
  g=3.6,G2=6,XP=0,ph=1.75,pm=.6,pt=.12,g1=-8.3,g2=-8.1,g3=-6,g4=-5.8,g5=-4,g6=-3.8,gr1=3.2,gr2=3.4,gr3=5,b1=1.0,b2=3.2,b3=3.4,b4=4.6,bf1=4.7,bf2=5.0,zp=6.6,aw=2.5,RT=13,RS=0.0,RL=.1,m0=0,ab=2.5,at=4.6,ax2=12).items(): par(n,v)
# camera: X,Y,Z,yaw,pitch,roll,f,v0-shift
cams={'A':[-7,-30,2.0,.18,.0,0,1100,0],'B':[-17,-20,2,.75,.0,0,700,0],'D':[24,-26,2.5,-.55,.04,0,650,0],'E':[-38,-19,2,1.0,.04,0,600,0],'F':[-4,-24,5,.45,-.03,0,1500,0]}
for k,v in cams.items():
    for n,a in zip(('X','Y','Z','yaw','pit','rol','f','sv'),v): par(k+n,a)
S=dict(A=(375,207),B=(375,239),D=(320,202),E=(320,209),F=(794,513))
def V(x): return dict(zip(names,x))
def proj(v,k,X):
    x,y,z=X; d=np.array([x-v[k+'X'],y-v[k+'Y'],z-v[k+'Z']],float); a=v[k+'yaw']; f=np.array([np.sin(a),np.cos(a),0]); r=np.array([np.cos(a),-np.sin(a),0]); u=np.array([0,0,1.])
    p=v[k+'pit']; F=f*np.cos(p)+u*np.sin(p); U=u*np.cos(p)-f*np.sin(p); c=v[k+'rol']; R=r*np.cos(c)+U*np.sin(c); U=U*np.cos(c)-r*np.sin(c)
    q=d@F; q=q if abs(q)>1e-3 else 1e-3
    return S[k][0]+v[k+'f']*(d@R)/q, S[k][1]+v[k+'sv']-v[k+'f']*(d@U)/q
# punten: (foto, x-uitdr, y-uitdr, z-uitdr, u of None, v of None)
O=[]
def add(k,X,Y,Z,u=None,w=None,s=1): O.append((k,X,Y,Z,u,w,s))
pav=['-o8','-o7','-o6','-o5','-o4','-o3','-o2','-o1','o1','o2','o3','o4','o5','o6','o7','o8']
for k,c,us in(('A','-C/2',[241,246.5,260,263,276.5,280,295,299.5,332,337,352,356,367.5,371.5,382.5,387]),('A','C/2',[534,537.5,547.5,551,561,565,577,581,608,612.5,625,629,637.5,641.5,650,654]),
  ('B','-C/2',[297.5,301,310,313,322,326,338,340.5,362,367,378,381,389.5,392.5,400,None]),('B','C/2',[499.5,502,508,511,517,518.5,526,529,544,547,553,556,561.5,564,570.5,None])):
    for e,u in zip(pav,us):
        if u: add(k,c+'+('+e+')','-p','(z3+z4)/2',u=u)
rec=['-r6','-r5','-r4','-r3','-r2','-r1','r1','r2','r3','r4','r5','r6']
for k,us in(('A',[392,403,408,437,441.5,450,455,465,469,496,500.5,None]),('B',[None,None,409,427,430,436.5,None,None,450,468,470.5,None])):
    for e,u in zip(rec,us):
        if u: add(k,e,'0','(z3+z4)/2',u=u)
wl=['w1','w2','w3','w4','w5','w6','w7','w8','w9','w10','w11']
for e,u in zip(wl,[234,222.5,218,206,201.5,169.5,165,152,147.5,135,122]): add('A','-C/2-'+e,'0','z4',u=u)
for e,u in zip(wl[2:],[656,664,668.5,692,696,703,707,715,718]): add('A','C/2+'+e,'0','z4',u=u)
add('B','C/2+w5','0','z4',u=573)
# hoogten
for X,Y,L in(('-C/2-o6','-p',[331,None,None,None,248.3,243.5,230,225,211]),('-C/2+o6','-p',[332,324,313,308,250,245,232,227,214]),('C/2-o6','-p',[329,319,311,306.5,253,248.5,236.5,231.5,219]),('C/2+w9','0',[327,319,311,305.5,254.5,250,239,None,None]),('-C/2-w9','0',[None,None,None,308.5,247.5,243,229,None,None]),('r1','0',[None,None,None,307,251.5,None,None,None,None])):
    for z,w in zip(['0','z1','z2','z3','z4','z5','z6','z7','z8'],L):
        if w: add('A',X,Y,z,w=w)
for X,Y,L in(('-C/2-o6','-p',[389,None,None,371,311.5,308,296,290,None]),('-C/2+o6','-p',[383,378,374,370,315,311,300,294,282]),('C/2+o6','-p',[379,376,372,369,322,318,308.5,304,295])):
    for z,w in zip(['0','z1','z2','z3','z4','z5','z6','z7','z8'],L):
        if w: add('B',X,Y,z,w=w)
# hoge eindgebouwen
hs=['-h7','-h6','-h5','-h4','-h3','-h2','-h1-hc+hc','h1','h2','h3','h4','h5','h6','h7']
H='(-C/2-hx)'; hb=['-(h1+h6+h5-h1)']
names_h=[('-h7',8),('-h6',39),('-h5',47),('-h4',86),('-h3',94),('-h2',125),('-h1',131.5),('h1',166),('h2',172),('h3',200),('h4',206),('h5',237),('h6',242),('h7',265)]
for e,u in names_h: add('B',H+'+('+e+')','-q','(u3+u4)/2',u=u)
for e,u in(('-h7-hc',655.5),('-h5',667),('-h4',680),('-h1',692.5),('h1',705),('h4',716),('h5',727),('h7+hc',738)): add('B','(C/2+hx)+('+e+')','-q','(u3+u4)/2',u=u)
for X,L in((H+'+h6',[404.5,393.5,381,373,304,297,283,275,207]),(H+'+h2',[406,396,383,374,301,293,277,270,196]),(H+'-h6',[None,400,385,376,295,285.5,270,261,180.5])):
    for z,w in zip(['0','u1','u2','u3','u4','u5','u6','u7','u8'],L):
        if w: add('B',X,'-q',z,w=w)
for z,w in zip(['0','u2','u3','u4','u5','u6'],[386,374,369,323,319.5,311]): add('B','C/2+hx-h7','-q',z,w=w)

HL='(-C/2-hx)'; HR='(C/2+hx)'; YC='(D/2-q)'
def rij(k,X,Y,zs,w,s=1):
    for z,a in zip(zs,w):
        if a: add(k,X,Y,z,w=a,s=s)
# D: ansicht ca. 1950, zuidelijk eindgebouw
for e,u in(('-h7-hc',285.5),('-h6',302),('-h5',308.5),('-h4',329),('-h3',331.5),('-h2',350.5),('-h1',355),('h1',378),('h2',381),('h3',402.5),('h4',407.5),('h5',434),('h6',437),('h7',460),('h7+hc',464.5)): add('D',HR+'+('+e+')','-q','u4',u=u)
rij('D',HR+'-h2-.5','-q',['0','u3','u4','u5','u6'],[332,309,255,249,240]); rij('D',HR+'+h2+.5','-q',['0','u3','u4','u5','u6','u8'],[336,311,254,248,237,174]); rij('D',HR+'+h6+.4','-q',['u4','u5','u6','u8'],[251.5,246,233.5,163.5])
SR=HR+'+h7+hc'
for e,u in(('-t7',468.5),('-t6',479.5),('-t5',481.5),('-t4',505),('-t3',508),('-t2',527),('0',540)): add('D',SR,YC+'+('+e+')','u8' if u==540 else 'u6',u=u)
add('D',SR,YC+'+D/2','u8',u=608); rij('D',SR,YC+'-t2-.5',['u4','u6','u8'],[255.5,238,172.5]); rij('D',SR,YC+'-t6-.4',['u4','u6'],[251,233])
for X,Y,Z,u,w in((HR,'-q-ov','zg',357.5,115.5),(SR+'+ov',YC,'zr',552.5,115),(SR+'+ov',YC+'+D/2+ov','ze',623,169),(HR+'-h7-hc-ov','-q-ov','ze',270,166.5)): add('D',X,Y,Z,u=u,w=w,s=.6)
# E: foto 1962, noordelijk eindgebouw
SL=HL+'-h7-hc'
for e,u in(('t7',110),('t6',121),('t5',124),('t4',152),('t3',155),('t2',175),('t1',179),('-t1',209),('-t2',212.5),('-t3',235),('-t4',238),('-t5',269),('-t6',272)): add('E',SL,YC+'+('+e+')','u6',u=u)
add('E',SL,YC+'+D/2','u6',u=107); add('E',SL,YC+'-D/2','u6',u=288); add('E',HL+'+h7+hc','-q','u6',u=370)
rij('E',SL,YC+'+t4+1',['u6','u8'],[177,122]); rij('E',SL,YC,['u6','u8'],[174.5,119.5]); rij('E',SL,YC+'-t4-1',['u4','u6','u8'],[188.5,172.5,116]); rij('E',HL,'-q',['u6','u8'],[176.5,124],.7); rij('E',HL+'+h7','-q',['u6','u8'],[182,134.5],.7)
for X,Y,Z,u,w in((HL,'-q-ov','zg',343,77),(SL+'-ov',YC,'zr',186,64),(SL+'-ov',YC+'+D/2+ov','ze',91,106),(HL+'+h7+hc+ov','-q-ov','ze',380,121)): add('E',X,Y,Z,u=u,w=w,s=.6)
# F: ansicht ca. 1920 (HUA 162849)
F=.45; TR=HR+'-h7-hc'
add('F',TR,'-q','u7',u=1397,s=F); add('F',TR,YC+'+t1','u8',u=1207,s=F); add('F',TR,YC+'-t1','u8',u=1264,s=F)
rij('F',TR,YC+'-t3',['u8'],[303],F); add('F',TR+'-ov',YC,'zr',u=1216,w=197,s=F*.6)
for e,u in(('-h6',1446),('-h5',1452),('-h4',1498)): add('F',HR+'+('+e+')','-q','u7',u=u,s=F)
rij('F',HR+'-h4','-q',['u4','u5','u6','u7','u8'],[457,449,424,414,304],F)
for e,u in zip(['g1','g2','g3','g4','g5','g6'],[79,91.5,210,222,332,342]): add('F',e,'-g','b2',u=u,s=F)
for e,u in(('XP-3*ph/3*1-pt',537),('XP-ph+pt',551),('XP-pm-pt',653),('XP-pm+pt',665),('XP+pm-pt',760),('XP+pm+pt',771),('XP+ph-pt',857),('XP+ph+pt',868)): add('F',e,'-G2','b2',u=u,s=F)
add('F','XP-ph-pt','-g','b2',u=447,s=F)
for e,u in(('gr1',921),('gr2',929),('gr3',1003)): add('F',e,'-g','b2',u=u,s=F)
rij('F','(g4+g5)/2','-g',['0','b1','b2','b3','b4'],[732,668,501,490,402],F); rij('F','g2','-g',['0','b1','b2','b3','b4'],[752,685,508,496,403],F)
rij('F','XP-ph+pt','-G2',['0','b1','b2','b3','b4'],[752,683,507,496,404],F); rij('F','XP+ph-pt','-G2',['0','b1','b2','b3','b4'],[717,652,498,486,402],F)
rij('F','gr2','-g',['0','b1'],[667,622],F); add('F','XP','-G2-.3','zp',u=729,w=271,s=F)
add('F','gr3','-g-aw','ab',u=1115,w=562,s=F); add('F','gr3','-g-aw','0',w=685,s=F); add('F','gr3','-g','at',w=393,s=F); add('F','ax2','-g','at',u=1407,w=390,s=F); add('F','ax2','-g-aw','ab',u=1525,w=538,s=F)
C=[(k,compile(X,'','eval'),compile(Y,'','eval'),compile(Z,'','eval'),u,w,s,X+'|'+Z) for k,X,Y,Z,u,w,s in O]
N0=len(names)
def lin(j):
    z=dict.fromkeys(names,0.); b=np.array([eval(c[j],{},z) for c in C],float); M=np.zeros((len(C),N0))
    for n,m in enumerate(names):
        z[m]=1.; M[:,n]=[eval(c[j],{},z) for c in C]-b; z[m]=0.
    return M,b
(MX,bX),(MY,bY),(MZ,bZ)=lin(1),lin(2),lin(3); K=np.array([c[0] for c in C]); mu=np.array([c[4] is not None for c in C]); mw=np.array([c[5] is not None for c in C]); U0=np.array([c[4] or 0 for c in C],float); W0=np.array([c[5] or 0 for c in C],float); SW=np.array([c[6] for c in C],float)
def res(x,full=False):
    v=V(x); P=np.c_[MX@x+bX,MY@x+bY,MZ@x+bZ]; R=[]
    for k in S:
        m=K==k; Q=P[m]-[v[k+'X'],v[k+'Y'],v[k+'Z']]; a,p,c=v[k+'yaw'],v[k+'pit'],v[k+'rol']; f=np.array([np.sin(a),np.cos(a),0]); r=np.array([np.cos(a),-np.sin(a),0]); u=np.array([0,0,1.])
        F=f*np.cos(p)+u*np.sin(p); U=u*np.cos(p)-f*np.sin(p); r,U=r*np.cos(c)+U*np.sin(c),U*np.cos(c)-r*np.sin(c); q=np.maximum(Q@F,.5)
        A=S[k][0]+v[k+'f']*(Q@r)/q; B=S[k][1]+v[k+'sv']-v[k+'f']*(Q@U)/q
        R+=[((A-U0[m])*SW[m])[mu[m]],((B-W0[m])*SW[m])[mw[m]]]
    if full: return R
    return np.concatenate(R+[PRI(v)])
def PRI(v): return np.concatenate([EXTRA(v),np.array([(v['o1']-.70)*(0 if SCH else 200)]+[v[k+'sv']/40 for k in S]+[v[k+'pit']*20 for k in S]+[v[k+'rol']*100 for k in S]+[(v['o8']-3.2)*.1,(v['hc']-.15)*50,(v['RL']-.1)*30,v['h8']-8,v['bf1']-5,v['bf2']-5,v['m0']])])
def rapport(x,g=2.5):
    R=res(x,True); r=np.abs(np.concatenate(R)); print('mediaan',np.median(r).round(2),'p90',np.quantile(r,.9).round(2),'max',r.max().round(1))
    for i,k in enumerate(S):
        for j,(m,t) in enumerate(((mu,'u'),(mw,'v'))):
            idx=np.where((K==k)&m)[0]
            for a,b in zip(idx,R[2*i+j]):
                if abs(b)>g: print(k,t,C[a][7],round(b,1))
import sys
from maat import ray as _r
import maat
SCH=True; SP=float(sys.argv[1]) if len(sys.argv)>1 else 1.435; LEN=float(sys.argv[2]) if len(sys.argv)>2 else 1.68
PERS=[('F',657,812,680,1,.06),('F',893,905,738,1,.06),('E',228,261,223,1,.08),('E',244,261,228,1,.08),('A',417,332,292,0,.08),('A',438,329,293,0,.08),('B',318,400,358,1,.08),('B',437,414,367,1,.08)]
def EXTRA(v):
    maat.v=v; r=[]
    for (u,w),j in(((30,938),0),((800,828),0),((1560,715),0),((30,983),1),((800,861),1),((1560,742.5),1)):
        o,d=_r('F',u,w); q=o+d*((-v['RL']-o[2])/d[2]); D=abs(q-o).max(); r.append((q[1]+v['RT']+j*SP+v['RS']*q[0])*60)
    for k,u,a,b,st,sg in PERS:
        z=-v['RL'] if st else 0.; o,d=_r(k,u,a); p=o+d*((z-o[2])/d[2]) if d[2]<-1e-4 else o+d*50; o,d=_r(k,u,b); t=np.hypot(*(p-o)[:2])/np.hypot(*d[:2]); r.append(((o+d*t)[2]-z-LEN)/sg)
    return np.array(r)
if __name__=='__main__':
    import time; old=json.load(open('fit2.json')); X1=[old.get(n,v) for n,v in zip(names,x0)]; t=time.time(); s=least_squares(res,X1,x_scale='jac',loss='soft_l1',f_scale=1.5,max_nfev=1500); print('nfev',s.nfev,round(time.time()-t,1),'s',s.message); v=V(s.x); rapport(s.x); e=EXTRA(v); print('spoor (mm)',(e[:6]/60*1000).round(0),'personen',(LEN+e[6:]*np.array([p[5] for p in PERS])).round(2))
    print({k:round(float(a),3) for k,a in v.items()}); json.dump({k:float(a) for k,a in v.items()},open('fit3.json','w'))
