"""Oude station van Bergen op Zoom (Staatsspoorwegen, 1863; eindgebouwen 1875; uitbouw 1915; gesloopt november 1970) - FreeCAD-model van de buitenkant.
Twee schakelbare voorzijden op hetzelfde gebouw: 'B Voorzijde ca. 1900' en 'C Uitbouw 1915'.
Assen: x langs de gevel (naar rechts gezien vanaf het Stationsplein), y naar het spoor, z omhoog; x = 0 midden van het gebouw, y = 0 gevelvlak van 1863, z = 0 perron/drempel. Invoer in m, model in mm.
Maten [F]: camera's van vijf foto's (1870, ca. 1900, ca. 1920, ca. 1950, 1962) samen vereffend, zie lokaal/fit3.py; schaal uit spoorwijdte 1435 en lichaamslengtes. [A] = aangenomen."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Oude_Station'
S_=os.path.dirname(os.path.abspath(__file__)); exec(open(S_+'/gereedschap.py').read())
import shapely.affinity as sa
uu=shapely.union_all
A_,B_,C_,D_,E_='A Eindgebouwen','B Voorzijde ca. 1900','C Uitbouw 1915','D Perronzijde en laag dak','E Spoor en plein'
# ---------------------------------------------------------------- hulp (m -> mm)
def R(x0,z0,x1,z1): return sbox(x0,z0,x1,z1)
def pp(P,y0,y1):
    r=[]
    for g in getattr(P,'geoms',[P]):
        if g.geom_type!='Polygon' or g.area<1e-5: continue
        r.append(Part.Face([Part.makePolygon([V(x*1000,y0*1000,z*1000) for x,z in q.coords]) for q in[g.exterior]+list(g.interiors)]).extrude(V(0,(y1-y0)*1000,0)))
    return comp(r)
def bx(x0,x1,y0,y1,z0,z1): return box(x0*1000,x1*1000,y0*1000,y1*1000,z0*1000,z1*1000)
def P3(n,x,y,z=0): return frame(n,V(x*1000,y*1000,z*1000))
VO,AC,LI,RE=(0,-1,0),(0,1,0),(-1,0,0),(1,0,0)                       # naar buiten: plein, spoor, links, rechts
def vijf(b,z0,z1,zt): return Polygon([(-b,z0),(b,z0),(b,z1),(0,zt),(-b,z1)])
def cyl(x,y,z0,z1,r): return Part.makeCylinder(r*1000,(z1-z0)*1000,V(x*1000,y*1000,z0*1000))
# ---------------------------------------------------------------- stijl- en regelwerk
def gevel(nm,M,W,panelen,open_,g,dik=.14,zp=.30):
    """W = omtrek (x,z), panelen = vlakken tussen stijlen en regels, open_ = openingen; stijlen 45 mm voor de panelen, bies langs elk paneel"""
    pan=uu(panelen).intersection(W); op_=uu(open_) if open_ else Polygon(); pan=pan.difference(op_)
    raam=W.difference(pan).difference(op_).difference(R(-99,-1,99,zp)); bies=uu([p.buffer(-.022,join_style=2).difference(p.buffer(-.05,join_style=2)) for p in getattr(pan,'geoms',[pan]) if p.area>.02])
    zet(nm+' - panelen',_tr(pp(W.difference(op_),0,dik),M),g,'paneel'); zet(nm+' - stijlen en regels',_tr(pp(raam,-.045,.002),M),g,'stijl'); zet(nm+' - biezen',_tr(pp(bies,-.016,.002),M),g,'bies')
    pl_=W.difference(op_).intersection(R(-99,0,99,zp)); zet(nm+' - plint',_tr(comp([pp(pl_,-.07,.002),pp(pl_.intersection(R(-99,zp-.05,99,zp)),-.085,-.07)]),M),g,'plintsteen')
LZ=[(.39,.715),(.918,3.335),(3.524,4.051),(4.273,4.80)]             # [F] vakken laag gebouw
HZ=[(.40,.74),(1.032,3.489),(3.742,4.229),(4.518,6.99)]              # [F] eindgebouwen
def vakken(l,Z): return [R(a,z0,b,z1) for a,b in l for z0,z1 in Z]
# ---------------------------------------------------------------- ramen en deuren (een keer getekend)
def rst(x0,x1,z0,z1,nc,nr,fr=.055,rd=.026):
    """raam: raster als vlak (kader fr, roeden rd)"""
    P=R(x0,z0,x1,z1); a0,a1,c0,c1=x0+fr,x1-fr,z0+fr,z1-fr; w,h=(a1-a0-(nc-1)*rd)/nc,(c1-c0-(nr-1)*rd)/nr
    return P.difference(uu([R(a0+i*(w+rd),c0+j*(h+rd),a0+i*(w+rd)+w,c0+j*(h+rd)+h) for i in range(nc) for j in range(nr)]))
TY={}                                            # naam -> lijst (deel, vorm, kleur)
def kamer(x0,x1,z0,z1,gord=True):
    d=[('kamer',bx(x0-.05,x1+.05,.42,.43,z0,z1),'nacht')]
    if gord:
        w=(x1-x0)*.30; q=[]
        for a,b,s in((x0+.03,x0+w,1),(x1-w,x1-.03,-1)):
            n=7; pt=[(a+(b-a)*i/n,.20+(.03 if i%2 else 0)) for i in range(n+1)]; q.append(Part.Face(Part.makePolygon([V(x*1000,y*1000,z0*1000+60) for x,y in pt+[(x,y+.008) for x,y in pt[::-1]]+pt[:1]])).extrude(V(0,0,(z1-z0-.1)*1000)))
        d.append(('gordijn',comp(q),'gordijn'))
    return d
def deur2(b,zt,zk,kl='deurbruin',glas=4,gord=True,zd=.02):
    """dubbele deur half breed b, bovenkant zt, kalf op zk; onderpaneel tot 0,95"""
    koz=R(-b,zd,b,zt).difference(R(-b+.06,zd,b-.06,zk)).difference(R(-b+.06,zk+.09,b-.06,zt-.06)); vl=[]
    for s in(-1,1):
        a0,a1=sorted((s*.006,s*(b-.065))); vl+=[R(a0,zd+.02,a1,zk-.01).difference(R(a0+.09,1.0,a1-.09,zk-.1)),rst(a0+.08,a1-.08,.99,zk-.09,1 if b<.6 else 2,glas,.012,.022)]
    boven=rst(-b+.05,b-.05,zk+.08,zt-.05,2 if b<.6 else 4,2,.045,.024)
    pan=[p for s in(-1,1) for a0,a1 in[sorted((s*.10,s*(b-.16)))] for p in(R(a0,.12,a1,.50),R(a0,.58,a1,.90))]
    return [('kozijn',comp([pp(koz,.03,.14),bx(-b+.02,b-.02,.0,.12,zk,zk+.075)]),'raamwit'),('vleugels',comp([pp(uu(vl),.075,.125)]+[pp(p.difference(p.buffer(-.03,join_style=2)),.06,.08) for p in pan]+[bx(-.02,.02,.06,.13,zd+.02,zk-.01)]),kl),('bovenlicht',pp(boven,.075,.115),'raamwit'),('glas',comp([bx(-b+.05,b-.05,.098,.102,.99,zk-.05),bx(-b+.05,b-.05,.094,.098,zk+.08,zt-.05)]),'glas'),('kruk',comp([Part.makeCylinder(9,60,V(45,20,1080),V(0,1,0)),buis((45,25,1080),(130,25,1080),9)]),'ijzer'),('dorpel',bx(-b,b,-.05,.16,-.02,.05),'plintsteen')]+kamer(-b,b,.05,zt,gord)
def schuifraam(b,z0,z1,zk,nc=2,ro=2,rb=1):
    """T-raam: onder nc x ro ruiten, boven nc x rb, kalf op zk"""
    koz=R(-b,z0,b,z1).difference(R(-b+.06,z0+.05,b-.06,z1-.06))
    return [('kozijn',comp([pp(koz,-.03,.13),bx(-b+.03,b-.03,-.02,.12,zk-.035,zk+.035),bx(-b-.05,b+.05,-.10,.05,z0-.06,z0+.005)]),'raamwit'),('ramen',comp([pp(rst(-b+.05,b-.05,z0+.04,zk,nc,ro),.045,.085),pp(rst(-b+.05,b-.05,zk,z1-.05,nc,rb),.045,.085)]),'raamwit'),('glas',bx(-b+.05,b-.05,.062,.066,z0+.05,z1-.05),'glas')]+kamer(-b,b,z0,z1)
def zijlicht(b,zt,zk): return [('kozijn',comp([pp(R(-b,.02,b,zt).difference(R(-b+.05,.95,b-.05,zk)).difference(R(-b+.05,zk+.09,b-.05,zt-.06)),.05,.13),bx(-b+.02,b-.02,.0,.12,zk,zk+.075)]),'raamwit'),('ramen',comp([pp(rst(-b+.04,b-.04,.94,zk+.01,2,4,.03,.022),.075,.115),pp(rst(-b+.04,b-.04,zk+.08,zt-.05,2,2,.03,.022),.075,.115)]),'raamwit'),('paneel',pp(R(-b+.09,.16,b-.09,.86).difference(R(-b+.13,.2,b-.13,.82)),.035,.055),'deurbruin'),('glas',bx(-b+.04,b-.04,.092,.096,.95,zt-.05),'glas')]+kamer(-b,b,.05,zt,False)
def topraam(b,z0,z1,zt,blind=False,nc=2,rz=None):
    P=vijf(b,z0,z1,zt); d=[('kozijn',pp(P.difference(P.buffer(-.06,join_style=2)),-.04,.12),'stijl')]
    if blind: return d+[('luik',comp([pp(P,.05,.09)]+[pp(P.intersection(R(x-.006,z0,x+.006,zt)),.04,.06) for x in np.arange(-b,b,.12)]),'paneel')]
    q=P.buffer(-.055,join_style=2); rz=rz or z0+(z1-z0)*.62; hout=[R(-.075,z0,.075,zt)]; bl=q.buffer(-.07,join_style=2).difference(hout[0])      # [F] twee draaiende vleugels, dikke middenstijl, 1870 en 1900
    roe=[R(-b,rz-.014,b,rz+.014)]+[R(k*(b+.0)/2-.014,z0,k*(b+.0)/2+.014,zt) for k in(-1,1) if nc>1]
    return d+[('vleugels',comp([pp(q.difference(bl),.05,.10),pp(q.intersection(R(-.03,z0,.03,zt)),.03,.055),pp(bl.intersection(uu(roe)),.06,.09)]),'deurbruin'),('glas',pp(q,.072,.076),'glas'),('kamer',pp(P.buffer(-.01),.30,.31),'nacht')]
TYPE={'Dubbele deur 1,40':deur2(.698,3.335,2.20),'Middendeur risaliet':deur2(.738,3.335,2.20),'Zijlicht risaliet':zijlicht(.348,3.335,2.20),'Deur wachtkamer':deur2(.722,3.489,2.35,'deurbruin',3),'Voordeur woning':deur2(.717,3.489,2.55,'deurbruin',1),
 'Schuifraam woning beneden':schuifraam(.73,1.06,3.489,2.66),'Schuifraam woning boven':schuifraam(.73,4.56,6.99,6.14),'Topgevelraam risaliet':topraam(.73,4.34,5.27,5.68),'Topgevelraam eindgebouw':topraam(.80,7.46,8.46,8.69,nc=1,rz=7.93),'Topgevelpaneel eindgebouw':topraam(.80,7.46,8.46,8.69,True)}
PL={}                                            # (type, groep) -> plaatsingen
def geef(t,g,*m): PL.setdefault((t,g),[]).extend(m)
# ---------------------------------------------------------------- daken: vlakken boven een plattegrond, zink met roeven
def dak(nm,stukken,g,kl='zinkdak',st=.92,d=.05):
    """stukken: (plattegrond, z-functie, roefrichting 'x' of 'y')"""
    pl_=[];rf=[]
    for P,z,ri in stukken:
        for q in getattr(P,'geoms',[P]):
            if q.geom_type!='Polygon' or q.area<.01: continue
            pl_.append(Part.Face(Part.makePolygon([V(x*1000,y*1000,z(x,y)*1000) for x,y in q.exterior.coords])).extrude(V(0,0,-d*1000)))
            x0,y0,x1,y1=q.bounds; a,b=(x0,x1) if ri=='y' else (y0,y1); n=max(1,round((b-a)/st)); 
            for i in range(n+1):
                s=a+(b-a)*i/n; s=min(max(s,a+.03),b-.03); L=shapely.LineString([(s,-99),(s,99)] if ri=='y' else [(-99,s),(99,s)]).intersection(q)
                for l in getattr(L,'geoms',[L]):
                    if l.length<.15: continue
                    (xa,ya),(xb,yb)=l.coords[0],l.coords[-1]; rf.append(staaf((xa*1000,ya*1000,z(xa,ya)*1000+12),(xb*1000,yb*1000,z(xb,yb)*1000+12),42,42))
    zet(nm+' - dakvlak',comp(pl_),g,kl); zet(nm+' - roeven',comp(rf),g,kl)
# ---------------------------------------------------------------- gootlijst langs een gebroken lijn, met schulprand, kroontjes en piron
def strook(pts,a,b): return Polygon([(x,z-a) for x,z in pts]+[(x,z-b) for x,z in pts[::-1]])
def schulp(x0,x1,z,h=.15,st=.21):
    n=max(1,round((x1-x0)/st)); s=(x1-x0)/n; q=[R(x0,z-h*.45,x1,z)]
    for i in range(n): c=x0+(i+.5)*s; q+=[shapely.Point(c,z-h*.45).buffer(s*.44,quad_segs=5),Polygon([(c-.03,z-h*.45),(c+.03,z-h*.45),(c,z-h*1.35)])]
    return uu(q).intersection(R(x0,z-9,x1,z)).difference(uu([shapely.Point(x0+(i+.5)*s,z-h*.42).buffer(.022,quad_segs=3) for i in range(n)]))
KROON=[]
def gootlijst(nm,M,pts,g,vlak_=(),kroon=True,uit_=.55,st=.33):
    """pts = bovenkant lijst (x,z) van links naar rechts; lokaal vlak y = 0 is de voorkant van de boeiplank; vlak_ = stukken (x0,x1,z) met schulprand"""
    (xa,za),(xb,zb)=pts[0],pts[-1]; p0=[(xa+.07,za)]+list(pts[1:-1])+[(xb-.07,zb)]; pts=[(xa-.068,za)]+list(pts[1:-1])+[(xb+.068,zb)]     # hoeken laten doorlopen
    zet(nm+' - boeiplank',_tr(comp([pp(strook(pts,.05,.30),0,.05),pp(strook(pts,0,.06),-.07,.07),pp(strook(pts,.06,.10),-.045,.05),pp(strook(pts,.27,.30),-.025,.05)]),M),g,'lijstwit')
    zet(nm+' - onderzijde goot',_tr(pp(strook(p0,.20,.235),.03,uit_),M),g,'stijl')
    if vlak_: zet(nm+' - schulprand',_tr(comp([pp(schulp(a,b,z),.06,.085) for a,b,z in vlak_]),M),g,'lijstwit')
    if kroon:
        for (xa,za),(xb,zb) in zip(pts,pts[1:]):
            L=math.hypot(xb-xa,zb-za); n=max(1,round(L/st)); KROON.extend((g,M*schuif((xa+(xb-xa)*(i+.5)/n)*1000,0,(za+(zb-za)*(i+.5)/n)*1000)) for i in range(n))
PIR=[]; SCH=[]; LAN=[]; HWA=[]
# ================================================================ A. eindgebouwen (1875) [F]
HX,HB,YF,YR,YC=20.13,5.44,-3.53,7.35,1.66      # YC = nok [F] foto's 1900 en ca. 1920
h1,h2,h3,h4,h5,h6,h7=.717,.955,2.182,2.44,3.891,4.151,5.274; t=lambda l:[(-b,-a) for a,b in l][::-1]+list(l)
hv=t([(h2,h3),(h4,h5),(h6,h7)])+[(-h1,h1)]; HW=Polygon([(-HB,0),(HB,0),(HB,7.86),(2.80,7.86),(0,9.44),(-2.80,7.86),(-HB,7.86)])
sv=t([(1.072,2.333),(2.511,4.179),(4.344,5.016)])+[(-.894,.894)]; SV_,SA_=YC-YF,YR-YC; HV,HA=1.6/(YC+3.3),1.6/(7.12-YC)      # diepte voor en achter de nok
GP=[Polygon([(-2.45,7.18),(-.93,7.18),(-.93,7.93),(-1.0,8.18)]),Polygon([(2.45,7.18),(.93,7.18),(.93,7.93),(1.0,8.18)]),vijf(.74,7.18,7.76,8.24)]
SG=[Polygon([(-4.9,7.30),(-1.10,7.30),(-1.10,8.60),(-4.9,7.44)]),Polygon([(4.9,7.30),(1.10,7.30),(1.10,8.60),(4.9,7.44)]),vijf(.97,7.33,8.54,8.85)]
OPB=[(-(h4+h5)/2,.725),(0,.717),((h4+h5)/2,.725)]
for e,nm in((-1,'Noordelijk eindgebouw'),(1,'Zuidelijk eindgebouw')):
    g=A_+'/'+nm; X=e*HX; M=P3(VO,X,YF); zuid=e>0
    ko=[R(c-b,0 if(not zuid or c==0) else 1.06,c+b,3.489) for c,b in OPB]; bo=[R(c-b,4.56,c+b,6.99) for c,b in OPB] if zuid else []
    smal=[] if zuid else [R(c-.46,4.58,c+.46,4.80) for c,_ in OPB]
    gevel(nm+' voorgevel',M,HW,vakken(hv,HZ)+GP,ko+bo+smal,g)
    if not zuid: zet(nm+' - ventilatieroosters',_tr(comp([pp(R(c-.46,4.58,c+.46,4.80).difference(R(c-.42,4.61,c+.42,4.77)),-.02,.05) for c,_ in OPB]+[bx(c-.42,c+.42,.02+.0,.05,4.62+.04*i,4.635+.04*i) for c,_ in OPB for i in range(4)]),M),g,'deurbruin')
    for c,b in OPB:
        geef('Voordeur woning' if zuid and c==0 else 'Schuifraam woning beneden' if zuid else 'Deur wachtkamer',g,M*schuif(c*1000,0,0))
        if zuid: geef('Schuifraam woning boven',g,M*schuif(c*1000,0,0))
    for s,n in((-1,LI),(1,RE)):                  # zijgevels
        l0,l1=(SV_,SA_) if s>0 else (SA_,SV_); SW=Polygon([(-l0,0),(l1,0),(l1,7.86),(0,9.54),(-l0,7.86)]); MS=P3(n,X+s*HB,YC); bui=s==e; so=[]                               # bui = kopgevel van het complex
        if zuid and bui: so=[R(-(3.345)-.73,1.06,-(3.345)+.73,3.489)]; geef('Schuifraam woning beneden',g,MS*schuif(-3345,0,0)) # [F] ansicht 1950
        attic=vijf(.80,7.46,8.46,8.69); geef('Topgevelraam eindgebouw' if zuid else 'Topgevelpaneel eindgebouw',g,MS)
        gevel(nm+(' kopgevel' if bui else ' binnenzijgevel'),MS,SW,vakken([(-l0+.175 if a<-5 else a,l1-.175 if b>5 else b) for a,b in sv],HZ)+SG,so+[attic],g)
        k=[(-l0-.57,7.90),(-l0+.23,8.0),(0,9.60),(l1-.23,8.0),(l1+.57,7.90)]; gootlijst(nm+(' kopgevel' if bui else ' binnenzijgevel'),P3(n,X+s*(HB+.57),YC),k,g,kroon=bui)
    MA=P3(AC,X,YR); ao=[R(c-b,0,c+b,3.489) for c,b in OPB]                   # perronzijde
    gevel(nm+' perrongevel',MA,R(-HB,0,HB,7.86),vakken(hv,HZ),ao,g)
    for c,b in OPB: geef('Deur wachtkamer',g,MA*schuif(c*1000,0,0))
    zv=lambda x,y:8.0+(y+3.3)*HV; zg=lambda x,y:9.5-.571*abs(x-X); W=HB+.60; m=2.627; yv=lambda a:-3.3+(1.5-.571*a)/HV
    gb=lambda s:Polygon([(X,-4.12),(X+s*2.80,-4.12),(X+s*m,-3.3),(X,yv(0))])
    voor=sbox(X-W,-3.3,X+W,YC).difference(uu([gb(-1),gb(1)])); goot=uu([sbox(X-W,-4.12,X-2.8,-3.3),sbox(X+2.8,-4.12,X+W,-3.3),Polygon([(X-2.8,-4.12),(X-m,-3.3),(X-2.8,-3.3)]),Polygon([(X+2.8,-4.12),(X+m,-3.3),(X+2.8,-3.3)])])
    dak(nm,[(voor,zv,'y'),(sbox(X-W,YC,X+W,7.12),lambda x,y:9.6-(y-YC)*HA,'y'),(goot,lambda x,y:7.9+(y+4.12)*.12,'y'),(sbox(X-W,7.12,X+W,7.94),lambda x,y:8.0-(y-7.12)*.12,'y'),(gb(-1),zg,'x'),(gb(1),zg,'x')],g)
    zet(nm+' - nokvorst',comp([buis(((X-W)*1000,YC*1000,9610),((X+W)*1000,YC*1000,9610),45),buis((X*1000,-4120,9510),(X*1000,1500,9510),45)]),g,'zinkdak')
    k=[(-W,7.90),(-2.8,7.90),(0,9.50),(2.8,7.90),(W,7.90)]; gootlijst(nm+' voorzijde',P3(VO,X,-4.12),k,g,[(-W,-2.8,7.62),(2.8,W,7.62)])
    gootlijst(nm+' perronzijde',P3(AC,X,7.94),[(-W,7.90),(W,7.90)],g,[(-W,W,7.62)],kroon=False)
    PIR.append((g,X,-4.12,9.48,1.12)); PIR.append((g,X+e*(HB+.57),YC,9.58,1.12))
    zet(nm+' - hangers topgevels',comp([comp([bx(X-.05,X+.05,-4.05,-3.95,8.55,9.3),Part.makeSphere(75,V(X*1000,-4000,8520))])]),g,'lijstwit')
    for s in(-1,1): HWA.append((g,X+s*(HB-.09),YF-.12,7.6))
for x in(16.87,23.0): SCH.append((A_+'/Zuidelijk eindgebouw',x,1.60,9.11,1))      # [F] snijpunt foto 1900 en ansicht 1920; k = kwartslagen, lange kant haaks op de gevel
SCH.append((A_+'/Noordelijk eindgebouw',-23.6,1.60,9.11,1))
LG=A_+'/Lantaarns en borden'; LAN+=[(LG,-HX-HB+.05,YF+.05,3.30,(-1,-1,0)),(LG,HX-HB+.02,YF,3.32,(-.53,-1,0))]      # [F] 1900: noordhoek schuin, zuidhoek iets minder schuin
# ================================================================ B. voorzijde ca. 1900 [F]
g=B_+'/Risalieten'; o1,o2,o3,o4,o5,o6,o7,o8=.738,.97,1.666,1.868,2.422,2.61,3.156,3.363; PX=7.1; NZ,NY,EZ,EY=7.04,3.70,5.0,-.50; hl=(NZ-EZ)/(NY-EY)
PW=Polygon([(-o8,0),(o8,0),(o8,5.66),(1.85,5.66),(0,6.71),(-1.85,5.66),(-o8,5.66)])
MIDV=[Polygon([(k*x,z) for x,z in((1.66,4.36),(.96,4.36),(.96,5.42),(.14,5.94),(.14,6.36),(1.66,5.54))]) for k in(-1,1)]      # [F] foto 1870
for e,nm in((-1,'Risaliet hal'),(1,'Risaliet wachtkamer')):
    X=e*PX; M=P3(VO,X,-.80); pv=t([(o4,o5),(o6,o7)]); pans=vakken(pv,LZ)+[R(a,3.524,b,4.051) for a,b in t([(o2,o3)])+[(-o1,o1)]]+MIDV
    gevel(nm+' voorgevel',M,PW,pans,[R(-o1,0,o1,3.335),R(o2,0,o3,3.335),R(-o3,0,-o2,3.335),vijf(.73,4.34,5.27,5.68)],g)
    geef('Middendeur risaliet',g,M); geef('Topgevelraam risaliet',g,M)
    for s in(-1,1): geef('Zijlicht risaliet',g,M*schuif(s*(o2+o3)*500,0,0)); gevel(nm+(' zijkant links' if s<0 else ' zijkant rechts'),P3(LI if s<0 else RE,X+s*o8,-.33),R(-.47,0,.47,5.66),vakken([(-.27,.27)],LZ),[],g)
    b=o8+.55; zp=lambda x,y:6.77-.568*abs(x-X); yv=lambda z:EY+(z-EZ)/hl; q=lambda s:Polygon([(X,-1.37),(X+s*1.85,-1.37),(X+s*1.85,yv(5.72)),(X,yv(6.77))]); fl=uu([sbox(X-b,-1.37,X-1.85,yv(5.72)),sbox(X+1.85,-1.37,X+b,yv(5.72))])
    dak(nm,[(q(-1),zp,'x'),(q(1),zp,'x'),(fl,lambda x,y:5.72,'y')],g); zet(nm+' - nokvorst',buis((X*1000,-1370,6780),(X*1000,3600,6780),40),g,'zinkdak')
    gootlijst(nm,P3(VO,X,-1.37),[(-b,5.72),(-1.85,5.72),(0,6.77),(1.85,5.72),(b,5.72)],g,[(-b,-1.85,5.44),(1.85,b,5.44)])
    for s,n in((-1,LI),(1,RE)): L=yv(5.72)+1.37; gootlijst(nm+(' links' if s<0 else ' rechts'),P3(n,X+s*b,-1.37+L/2),[(-L/2,5.72),(L/2,5.72)],g,[(-L/2,L/2,5.44)])
    PIR.append((g,X,-1.37,6.75,1.0)); zet(nm+' - hanger',comp([bx(X-.045,X+.045,-1.32,-1.23,6.0,6.6),Part.makeSphere(65,V(X*1000,-1275,5980))]),g,'lijstwit')
    HWA.append((g,X+e*(-1)*(o8+.08),-.08,5.0))
g=B_+'/Tussenleden en vleugels'; r1,r2,r3,r4,r5,r6=.148,.637,.838,2.269,2.495,3.034; TT=PX-o8
gevel('Tussenlid',P3(VO,0,0),R(-TT,0,TT,5.15),vakken(t([(r1,r2),(r5,r6),(3.23,TT-.02)]),LZ)+[R(a,z0,b,z1) for a,b in t([(r3,r4)]) for z0,z1 in LZ[2:]],[R(r3,0,r4,3.335),R(-r4,0,-r3,3.335)],g)
for s in(-1,1): geef('Dubbele deur 1,40',g,P3(VO,s*(r3+r4)/2,0))
VL=[(3.42,3.871),(4.083,4.592),(6.415,6.932),(7.138,7.50)]
for e,nm in((-1,'Vleugel noord'),(1,'Vleugel zuid')):
    f=(lambda l:[tuple(sorted((e*(PX+a),e*(PX+b)))) for a,b in l]); a,b=sorted((e*(PX+o8),e*(HX-HB))); d=f([(4.813,6.209)])[0]
    gevel(nm,P3(VO,0,0),R(a,0,b,5.15),vakken(f(VL),LZ)+[R(d[0],z0,d[1],z1) for z0,z1 in LZ[2:]],[R(d[0],0,d[1],3.335)],g); geef('Dubbele deur 1,40',g,P3(VO,(d[0]+d[1])/2,0))
gv=B_+'/Dak voorzijde'; pavs=uu([Polygon([(e*PX,yv(6.77)),(e*PX+1.85,yv(5.72)),(e*PX+o8+.55,yv(5.72)),(e*PX+o8+.55,EY-1),(e*PX-o8-.55,EY-1),(e*PX-o8-.55,yv(5.72)),(e*PX-1.85,yv(5.72))]) for e in(-1,1)])
dak('Dak voorzijde 1863',[(sbox(-14.70,EY,14.70,NY).difference(pavs),lambda x,y:EZ+hl*(y-EY),'y')],gv,st=.62)
for a,b,n in((-14.70,-PX-o8-.55,'noord'),(-PX+o8+.55,PX-o8-.55,'midden'),(PX+o8+.55,14.70,'zuid')): c=(a+b)/2; w=(b-a)/2; gootlijst('Goot voorzijde '+n,P3(VO,c,EY),[(-w,EZ),(w,EZ)],gv,[(-w,w,EZ-.28)],kroon=False,uit_=.5)
LAN+=[(B_+'/Lantaarns en klok',-PX-o8+.05,-.75,3.51,(-1,-1,0))]      # [F] alleen aan de hoek van het eerste risaliet
# ================================================================ C. uitbouw 1915 [F]
g=C_+'/Glazen voorgevel'; YG,YP=-4.074,-7.42; XP,PH=-4.99,2.711; CZ0,CZ1,CZ2,CZ3=.96,3.447,3.615,4.913; HXI=HX-HB
def glasvak(l): return [R(a,z0,b,z1) for a,b in l for z0,z1 in((CZ0,CZ1),(CZ2,CZ3))]
def raster(l,nc=3): return uu([uu([rst(a,b,CZ0,CZ1,nc,3,.045,.03),rst(a,b,CZ2,CZ3,nc,2,.045,.03)]) for a,b in l])
def glasgevel(nm,M,W,l,pan,g,deur=None):
    gevel(nm,M,W,pan,glasvak(l)+([deur] if deur is not None else []),g,.12); zet(nm+' - ramen',_tr(pp(raster(l),.03,.075),M),g,'raamwit'); zet(nm+' - glas',_tr(pp(uu(glasvak(l)),.05,.054),M),g,'glas')
gl=[(-HXI+.10,-13.27),(-13.108,-11.455),(-11.281,-9.639)]; gr=[(XP+PH+.12,-.55),(-.38,1.233),(1.41,3.02)]; rr=[(3.20+i*1.91,3.20+i*1.91+1.74) for i in range(6)]
glasgevel('Glaswand noord',P3(VO,0,YG),R(-HXI,0,XP-PH,5.31),gl,[R(a,.36,b,.84) for a,b in gl]+[R(-9.46,.36,XP-PH-.14,.84),R(-9.46,1.0,XP-PH-.14,3.447),R(-9.46,3.615,XP-PH-.14,4.913)],g)
glasgevel('Glaswand zuid',P3(VO,0,YG),R(XP+PH,0,HXI,5.31),gr+[rr[i] for i in(0,1,3,4,5)],[R(a,.36,b,.84) for a,b in gr+[rr[i] for i in(0,1,3,4,5)]]+[R(rr[2][0],2.60,rr[2][1],4.913)],g,R(rr[2][0],0,rr[2][1],2.45))
gp=C_+'/Portaal'; pk=[(-PH+.10,-1.008),(-.804,.804),(1.008,PH-.10)]
glasgevel('Portaal voorzijde',P3(VO,XP,YP),R(-PH,0,PH,5.30),pk,[R(a,.36,b,.84) for a,b in pk],gp)
for s,n,nm in((-1,LI,'links'),(1,RE,'rechts')):
    sg=-s; dy=lambda y:sg*((YG+YP)/2-y)*-1 if False else (y-(YG+YP)/2)*(-1 if s<0 else 1)     # lokale x langs de zijkant
    w=lambda a,b:tuple(sorted((dy(a),dy(b)))); D=(YG-YP)/2; dd=w(-4.93,-6.56); zl=w(-4.30,-4.72); z3=w(-6.78,-7.16); M=P3(n,XP+s*PH,(YG+YP)/2)
    op_=[R(dd[0],0,dd[1],2.85),R(dd[0],3.12,dd[1],CZ3),*[R(a,z0,b,z1) for a,b in(zl,z3) for z0,z1 in((CZ0,CZ1),(CZ2,CZ3))]]
    gevel('Portaal zijkant '+nm,M,R(-D,0,D,5.30),[R(a,.36,b,.84) for a,b in(zl,z3)],op_,gp,.12)
    zet('Portaal zijkant %s - ramen'%nm,_tr(pp(uu([rst(dd[0],dd[1],3.12,3.72,3,1,.05,.035),rst(dd[0],dd[1],3.67,CZ3,3,2,.05,.035)]+[rst(a,b,z0,z1,1,k,.045,.03) for a,b in(zl,z3) for z0,z1,k in((CZ0,CZ1,3),(CZ2,CZ3,2))]),.03,.075),M),gp,'raamwit'); zet('Portaal zijkant %s - glas'%nm,_tr(pp(uu(op_[1:]),.05,.054),M),gp,'glas')
    bl=[]
    for a,b in((dd[0]+.02,(dd[0]+dd[1])/2-.01),((dd[0]+dd[1])/2+.01,dd[1]-.02)): bl+=[R(a,.12,b,2.83).difference(R(a+.1,1.0,b-.1,2.70)),rst(a+.09,b-.09,.99,2.71,2,4,.015,.025)]
    zet('Portaal zijkant %s - stoep'%nm,_tr(bx(dd[0]-.02,dd[1]+.02,-.30,.12,-.09,.11),M),gp,'plintsteen')
    zet('Portaal zijkant %s - deuren'%nm,_tr(comp([pp(uu(bl),.03,.08)]+[pp(R(a+.13,.18,a+.72,.86).difference(R(a+.17,.22,a+.68,.82)),.015,.04) for a in(dd[0],(dd[0]+dd[1])/2)]),M),gp,'deurbruin'); zet('Portaal zijkant %s - deurglas'%nm,_tr(pp(R(dd[0]+.05,1.0,dd[1]-.05,2.75),.055,.058),M),gp,'glas')
ZK=5.55; YK=NY-(NZ-ZK)/hl; zc=lambda x,y:5.36+(y+4.50)*(ZK-5.36)/(YK+4.50); zo=lambda x,y:NZ-hl*(NY-y); hz=1.55/2.93; zq=lambda x,y:6.90-hz*abs(x-XP); dq=lambda z:(6.90-z)/hz      # [F] knik en kielgoot op de ansicht
q=lambda s:Polygon([(XP,-7.86),(XP+s*2.93,-7.86),(XP+s*2.93,-4.50),(XP+s*dq(5.36),-4.50),(XP+s*dq(ZK),YK),(XP,NY-(NZ-6.90)/hl)]); gd=C_+'/Dak uitbouw'
dak('Dak uitbouw',[(sbox(-14.70,-4.50,14.70,YK).difference(uu([q(-1),q(1)])),zc,'y'),(sbox(-14.70,YK,14.70,NY).difference(uu([q(-1),q(1)])),zo,'y')],gd,st=.92); dak('Portaal',[(q(-1),zq,'x'),(q(1),zq,'x')],gp,st=1.1)
for a,b,n in((-14.70,XP-2.93,'noord'),(XP+2.93,14.45,'zuid')): c=(a+b)/2; w=(b-a)/2; gootlijst('Goot uitbouw '+n,P3(VO,c,-4.50),[(-w,5.36),(w,5.36)],gd,kroon=False,uit_=.42)
for s,n,nm in((-1,LI,'links'),(1,RE,'rechts')): gootlijst('Goot portaal '+nm,P3(n,XP+s*2.93,(-7.86-4.5)/2),[(-1.60,5.35),(1.60,5.35)],gp,kroon=False,uit_=.2)
ped=Polygon([(-2.86,5.26),(2.86,5.26),(0,6.75)])
zet('Portaal - fronton',_tr(comp([pp(ped,.06,.12)]),P3(VO,XP,YP+.22)),gp,'paneel'); zet('Portaal - frontonlijst',_tr(comp([pp(strook([(-2.96,5.35),(0,6.90),(2.96,5.35)],0,.19),-.02,.68),pp(strook([(-2.98,5.37),(0,6.94),(2.98,5.37)],0,.07),-.09,.68),pp(R(-2.875,5.07,2.875,5.31),0,.68),pp(R(-2.96,5.25,2.96,5.34),-.07,.40)]),P3(VO,XP,YP-.35)),gp,'lijstwit')
def klok(x,y,z,r,n=VO,uur=8,mi=35):               # [F] op de ansicht staat de klok op 8.35 uur
    M=P3(n,x,y,z); wz=lambda b,l0,l1,d,h:_tr(profiel_xz([(-b,l0),(b,l0),(b*.45,l1),(-b*.45,l1)],d),App.Rotation(V(0,1,0),h).toMatrix())
    return [('kast',_tr(comp([Part.makeCylinder(r*1000+16,60,V(0,-60,0),V(0,1,0)).cut(Part.makeCylinder(r*1000,30,V(0,-61,0),V(0,1,0)))]),M),'ijzer'),('wijzerplaat',_tr(Part.makeCylinder(r*1000-1,8,V(0,-40,0),V(0,1,0)),M),'bord'),
     ('cijfers en wijzers',_tr(comp([_tr(bx(-.005*(1+(i%3==0)),.005*(1+(i%3==0)),-.044,-.040,r*(.80 if i%3 else .74),r*.92),App.Rotation(V(0,1,0),i*30).toMatrix()) for i in range(12)]+[wz(.017,-.05,r*.54,-.048,uur*30+mi/2),wz(.012,-.07,r*.86,-.053,mi*6),Part.makeCylinder(20,16,V(0,-56,0),V(0,1,0))]),M),'wijzer')]
def profiel_xz(p,y): return Part.Face(Part.makePolygon([V(a*1000,y*1000,b*1000) for a,b in p+p[:1]])).extrude(V(0,4,0))
for d,s,k in klok(XP+.05,YP+.24,5.85,.35): zet('Portaalklok - '+d,s,gp,k)
# zonnescherm voor de wachtkamer 1e en 2e klasse
gz=C_+'/Zonnescherm'; x0,x1,ya,yb,za,zb=3.11,13.95,YG-.06,YG-3.05,4.98,2.10
xv=13.61; xn=lambda t:10.24+(9.57-10.24)*t; tv=lambda t:(ya+(yb-ya)*t,za+(zb-za)*t)      # [F] voorhoek rechts en naad in het doek, t = 0 boven, 1 voor
def vlak(p,d=8): return Part.Face(Part.makePolygon([V(x*1000,y*1000,z*1000) for x,y,z in p+p[:1]])).extrude(V(0,0,-d))
zet('Zonnescherm - doek links',vlak([(x0,*tv(0)),(xn(0),*tv(0)),(xn(1),*tv(1)),(x0,*tv(1))]),gz,'doek2'); zet('Zonnescherm - doek rechts',vlak([(xn(0),*tv(0)),(x1,*tv(0)),(xv,*tv(1)),(xn(1),*tv(1))]),gz,'doek')
nb=round((x1-x0)/.11); bb=(x1-x0)/nb
for k,kl in((0,'doek'),(1,'doekstreep')): zet('Zonnescherm - valletje '+('licht','streep')[k],comp([bx(x0+i*bb+(.06 if k else 0),x0+i*bb+(bb if k else .06),yb-.008,yb,zb-.30,zb+.03) for i in range(nb)]),gz,kl)
zet('Zonnescherm - stangen',comp([buis((x0*1000,yb*1000+30,zb*1000-20),(x1*1000,yb*1000+30,zb*1000-20),22)]+[buis((x*1000,ya*1000,za*1000-40),(x*1000,yb*1000,zb*1000-30),16) for x in np.linspace(x0,xv,5)]+[buis((x*1000,ya*1000,2300),(x*1000,yb*1000,zb*1000-20),14) for x in(x0+.03,x1-.03)]),gz,'ijzer')
zet('Zonnescherm - randlat',staaf((x0*1000+45,ya*1000,za*1000+22),(x0*1000+45,yb*1000,zb*1000+22),90,40),gz,'stijl')
nt=34; dr=lambda t:x1-(x1-xv)*t
for k,kl in((0,'doek'),(1,'doekstreep')): zet('Zonnescherm - zijflap rechts '+('licht','streep')[k],comp([vlak([(dr(a),tv(a)[0],tv(a)[1]+.004),(x1,tv(a)[0],tv(a)[1]+.004),(x1,tv(b)[0],tv(b)[1]+.004),(dr(b),tv(b)[0],tv(b)[1]+.004)]) for i in range(1,nt) for a,b in[((i+.55*k)/nt,(i+(1 if k else .55))/nt)]]),gz,kl)
for x,n in((x0,'noord'),(x1,'zuid')):              # gestreepte zijdoeken
    Q=Polygon([(ya,1.95),(yb,1.95),(yb,zb-.02),(ya,za-.02)]); st_=uu([R(yb+.09*i,0,yb+.09*i+.036,9) for i in range(40)])
    for P,k,nmm in((Q.difference(st_),'doek','licht'),(Q.intersection(st_),'doekstreep','streep')): zet('Zonnescherm - zijdoek %s %s'%(n,nmm),comp([Part.Face(Part.makePolygon([V(x*1000,a*1000,b*1000) for a,b in q_.exterior.coords])).extrude(V(8,0,0)) for q_ in getattr(P,'geoms',[P]) if q_.geom_type=='Polygon']),gz,k)
# windscherm onder het zijdoek: vier ruiten aan de pleinkant, dicht deel tegen de gevel, vlakke borstwering zonder plint [F]
MT=P3(LI,x0,(ya+yb)/2); wd=(ya-yb)/2; yt=(ya+yb)/2; gr_=[4.74,5.31,5.87,6.44,6.97]; tl=[(a_+yt+.025,b_+yt-.025) for a_,b_ in zip(gr_,gr_[1:])]; ru=uu([R(a,1.10,b,1.88) for a,b in tl])
zet('Windscherm - wand',_tr(pp(R(-wd,0,wd,1.97).difference(ru),0,.05),MT),gz,'paneel'); zet('Windscherm - dorpel en stijl',_tr(comp([bx(-wd,wd,-.045,.0,.93,.985),bx(wd-.075,wd+.02,-.03,.07,-.02,zb+.02),bx(-wd,wd,-.02,.0,1.90,1.97)]),MT),gz,'lijstwit'); zet('Windscherm - glas',_tr(pp(ru,.02,.024),MT),gz,'glas')
# ================================================================ D. laag dak achterzijde, perrongevel, perronkap [F/A]
g=D_+'/Dak'; dak('Dak spoorzijde',[(sbox(-14.70,NY,14.70,8.05),lambda x,y:NZ-hl*(y-NY),'y')],g,st=.62); zet('Nokvorst laag dak',buis((-14700,NY*1000,NZ*1000+8),(14700,NY*1000,NZ*1000+8),45),g,'zinkdak')
zet('Perrongevel - bovenmuur',bx(-HXI,HXI,YR+.01,YR+.13,4.95,5.18),D_+'/Perrongevel','stijl')
g=D_+'/Perrongevel'; U=2*HXI; nk=9; st_=.19; ob=1.396; pw=(U-nk*ob-(3*nk+3)*st_)/(2*nk+2); x=-HXI+st_; pans=[];ops=[]
for i in range(nk+1):
    for _ in range(2): pans.append((x,x+pw)); x+=pw+st_
    if i<nk: ops.append((x,x+ob)); x+=ob+st_
MA=P3(AC,0,YR); gevel('Perrongevel laag gebouw',MA,R(-HXI,0,HXI,5.0),vakken(pans,LZ)+[R(a,z0,b,z1) for a,b in ops for z0,z1 in LZ[2:]],[R(a,0,b,3.335) for a,b in ops],g)
for a,b in ops: geef('Dubbele deur 1,40',g,MA*schuif((a+b)*500,0,0))
g=D_+'/Perronkap'; XK=HX+HB+.35; Yk,Yt=10.05,12.42; zk=lambda x,y:4.86-(y-7.4)*.150
dak('Perronkap',[(sbox(-XK,7.42,XK,Yt),zk,'y')],g,st=.92,d=.035); kn=12; KX=[-XK+.35+i*(2*XK-.7)/kn for i in range(kn+1)]
SPR=[-XK+.12+i*(2*XK-.24)/48 for i in range(49)]; zet('Perronkap - spanten',comp([staaf((x*1000,7420,zk(x,7.42)*1000-120),(x*1000,Yt*1000-60,zk(x,Yt)*1000-120),75,150) for x in SPR]),g,'kapdek')
zet('Perronkap - beschot',Part.Face(Part.makePolygon([V(a*1000,b*1000,zk(a,b)*1000-37) for a,b in((-XK,7.42),(XK,7.42),(XK,Yt),(-XK,Yt),(-XK,7.42))])).extrude(V(0,0,-12)),g,'kapdek')
zd_=zk(0,Yk)-.20; zet('Perronkap - draagbalk',comp([bx(-XK,XK,Yk-.09,Yk+.09,zd_-.24,zd_),bx(-XK,XK,7.36,7.46,zk(0,7.42)-.40,zk(0,7.42)-.20)]),g,'stijl')
ko=comp([bx(-.17,.17,-.17,.17,0,.55),bx(-.15,.15,-.15,.15,.55,.60),bx(-.095,.095,-.095,.095,.60,zd_-.24),bx(-.13,.13,-.13,.13,zd_-.62,zd_-.56),bx(-.15,.15,-.15,.15,zd_-.30,zd_-.24)]+[bx(-.115,.115,-.115,.115,1.15+.0,1.19)]+[profiel([(s*95,(zd_-.95)*1000),(s*560,(zd_-.32)*1000),(s*560,(zd_-.245)*1000),(s*450,(zd_-.245)*1000),(s*95,(zd_-.76)*1000)],-45,45) for s in(-1,1)]+[_tr(profiel([(s*95,(zd_-.95)*1000),(s*560,(zd_-.32)*1000),(s*560,(zd_-.245)*1000),(s*450,(zd_-.245)*1000),(s*95,(zd_-.76)*1000)],-45,45),kwart(1)) for s in(-1,1)])
reeks('Perronkap - stijlen',ko,[schuif(x*1000,Yk*1000,0) for x in KX],g,'stijl')
zt=zk(0,Yt); gootlijst('Perronkap spoorzijde',P3(AC,0,Yt+.02),[(-XK,zt+.06),(XK,zt+.06)],g,[(-XK,XK,zt-.20)],kroon=False,uit_=.1)
for s,n,nm in((-1,LI,'noord'),(1,RE,'zuid')): b=(Yt-7.42)/2; k=[(-b,zk(0,Yt)+.06),(b,zk(0,7.42)+.06)]; k=k if s<0 else [(-b,zk(0,7.42)+.06),(b,zk(0,Yt)+.06)]; gootlijst('Perronkap kopzijde '+nm,P3(n,s*(XK+.02),(Yt+7.42)/2),k,g,kroon=False,uit_=.1)
SCH.append((D_+'/Dak',-.60,3.35,6.47,0)); SCH.append((B_+'/Dak voorzijde',-11.5,3.45,6.47,0))
g=C_+'/Dak uitbouw'; sx,sy=-11.55,3.52            # [F] ansicht 1920: gemetselde schoorsteen met kap en pijp
zet('Schoorsteen met pijp - metselwerk',comp([bx(sx-.42,sx+.42,sy-.30,sy+.30,6.45,7.59),bx(sx-.45,sx+.45,sy-.33,sy+.33,7.57,7.67)]),g,'schoorsteen')
zet('Schoorsteen met pijp - kap',veelvlak([[(sx*1000+a*k,sy*1000+b*k2,z) for a,b in q] for q,k,k2,z in(([(-1,-1),(-1,1),(1,1),(1,-1)],450,330,7670),([(-1,-1),(1,-1),(1,1),(-1,1)],110,110,8120))]+[[(sx*1000+a*450,sy*1000+b*330,7670),(sx*1000+c*450,sy*1000+d*330,7670),(sx*1000+c*110,sy*1000+d*110,8120),(sx*1000+a*110,sy*1000+b*110,8120)] for (a,b),(c,d) in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))]),g,'zinkdak')
zet('Schoorsteen met pijp - pijpen',comp([cyl(sx,sy,8.10,8.93,.10),cyl(sx,sy,8.12,8.18,.13),cyl(sx-.09,sy-.11,8.27,9.66,.055)]),g,'zinkdak')
for g,x,zt in((B_+'/Dak voorzijde',1.03,11.9),(C_+'/Dak uitbouw',-2.5,12.2)): zet('Vlaggenmast '+g[0],comp([Part.makeCone(55,28,(zt-6.95)*1000,V(x*1000,3700,6950)),Part.makeSphere(60,V(x*1000,3700,zt*1000))]),g,'raamwit')
def pijp(x,y,z0,z1,r): return [cyl(x,y,z0,z1-.10,r),cyl(x,y,z1-.36,z1-.32,r*1.35),cyl(x,y,z1-.10,z1-.06,r*1.7),Part.makeCone(r*1700,15,60,V(x*1000,y*1000,z1*1000-60))]
zet('Kachelpijp B',comp(pijp(8.85,3.2,6.4,9.15,.10)),B_+'/Dak voorzijde','zinkdak')
zet('Kachelpijpen C',comp(pijp(9.95,1.57,5.9,8.21,.08)+pijp(10.34,5.0,6.2,7.98,.065)),C_+'/Dak uitbouw','zinkdak')
# borden met opschrift
FT=next(f for f in('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf','/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/noto/NotoSans-Bold.ttf','/usr/share/fonts/liberation/LiberationSans-Bold.ttf') if os.path.exists(f))
def tekst(s,h,breed):
    """letters als platte vlakken, gecentreerd, dikte 6 mm naar buiten (-y); via matplotlib-letteromtrek"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P=None
    for q in TextPath((0,0),s,size=100,prop=FontProperties(fname=FT)).to_polygons():
        if len(q)>3: p=Polygon(q).buffer(0); P=p if P is None else P.symmetric_difference(p)
    a,b,c,d=P.bounds; k=min(h/(d-b),breed/(c-a)); P=sa.scale(sa.translate(P,-(a+c)/2,-(b+d)/2),k,k,origin=(0,0)); return pp(P.simplify(.0005),-.006,0)
def bord(nm,s,M,b,h,g,sch=False):
    P=R(-b/2,-h/2,b/2,h/2); zet('Bord %s'%nm,_tr(comp([pp(P,-.03,0),pp(P.difference(P.buffer(-.025,join_style=2)),-.04,0)]),M),g,'bord'); zet('Bord %s - letters'%nm,_tr(tekst(s,h*.52,b*.88),M*schuif(0,-30,0)),g,'letterz')
g=D_+'/Borden en perronklok'
for i,s in((8,'ARBEIDERSLOKAAL'),(6,'WACHTKAMER 1e 2e KLASSE'),(5,'RESTAURATIE'),(4,'UITGANG'),(2,'WACHTKAMER 3e KLASSE'),(1,'BAGAGE')): a,b=ops[i]; bord(s.lower(),s,MA*schuif((a+b)*500,-60,3430),1.5,.30,g)
bord('stationsnaam','BERGEN OP ZOOM',P3(AC,0,Yt-.10,3.42),4.2,.46,g); zet('Bord stationsnaam - hangers',comp([buis((x*1000,(Yt-.09)*1000,3640),(x*1000,(Yt-.09)*1000,4050),10) for x in(-1.7,1.7)]),g,'ijzer')
for n,k0 in((LI,'noord'),(RE,'zuid')):
    s=-1 if n==LI else 1
    for d,q_,k in klok(-6.6+s*.06,9.2,2.95,.33,n): zet('Perronklok %s - %s'%(k0,d),q_,g,k)
zet('Perronklok - ophanging',buis((-6600,9200,3300),(-6600,9200,4300),16),g,'ijzer')
for d,s,k in klok(0,-.05,3.78,.36): zet('Gevelklok - '+d,s,B_+'/Lantaarns en klok',k)
# perronbanken
bk=comp([bx(-1.,1.,.0+.09*i,.07+.09*i,.44,.48) for i in range(5)]+[bx(-1.,1.,-.03,0,.56+.12*i,.64+.12*i) for i in range(3)]); reeks('Perronbank - zitting',bk,[P3(VO,x,YR+.28).multiply(schuif(0,0,0)) for x in(-11.9,-2.3,3.6,12.4,-20.1+2.0)],D_+'/Borden en perronklok','stijl')
reeks('Perronbank - poten',comp([bx(x-.02,x+.02,0,.44,0,.44) for x in(-.85,0,.85)]+[bx(x-.02,x+.02,-.04,0,0,.92) for x in(-.85,0,.85)]),[P3(VO,x,YR+.28) for x in(-11.9,-2.3,3.6,12.4,-18.1)],D_+'/Borden en perronklok','ijzer')
# ================================================================ E. perrons, spoor, plein
g=E_+'/Perrons'; XS=62.; zr=-.31; zet('Eerste perron',comp([bx(-XS,XS,YR,12.10,-.9,0),bx(-XS,XS,12.10,12.42,-.9,.005)]),g,'perron'); zet('Eilandperron',bx(-XS,XS,15.62,19.30,-.9,0),g,'perron')
zet('Perronranden',comp([bx(-XS,XS,a,b,-.16,.012) for a,b in((12.12,12.44),(15.60,15.92),(19.00,19.32))]),g,'plintsteen')
g=E_+'/Spoor'; SP=(14.02,20.92); zet('Ballastbed',comp([bx(-XS,XS,12.44,15.60,-.95,zr-.13),bx(-XS,XS,19.32,23.6,-.95,zr-.13)]),g,'ballast')
rp=[(-62,0),(62,0),(62,12),(9,26),(9,95),(34,103),(34,132),(-34,132),(-34,103),(-9,95),(-9,26),(-62,12)]
zet('Spoorstaven',comp([profiel([(y*1000+s*752+a,zr*1000-132+b) for a,b in rp],-XS*1000,XS*1000) for y in SP for s in(-1,1)]),g,'spoorstaal')
reeks('Dwarsligger',bx(-.12,.12,-1.3,1.3,zr-.29,zr-.128),[schuif((-XS+.4+i*.78)*1000,y*1000,0) for y in SP for i in range(int(2*XS/.78))],g,'biels')
zet('Spoor in het plein',comp([bx(-XS,XS,-12.80-j*1.50-.035,-12.80-j*1.50+.035,-.25,-.072) for j in(0,1)]),E_+'/Plein','spoorstaal')
zet('Stoep voor het station',comp([bx(-27.2,27.2,YF-1.3,YR,-.25,-.02)]),E_+'/Plein','trottoir')
# eilandperronlantaarn (HUA 162850): gietijzer, 3,8 m
lp=comp([draai([(0,0),(230,0),(230,60),(190,90),(180,200),(140,260),(150,560),(165,600),(120,640),(105,680),(80,700),(62,1500),(50,2500),(72,2540),(72,2580),(48,2610),(60,2680),(20,2720),(0,2720)]),buis((-200,0,2440),(200,0,2440),14)]+[Part.makeSphere(24,V(s*200,0,2440)) for s in(-1,1)])
beug=[buis(a,b,11) for s in(-1,1) for d in((1,0),(0,1)) for a,b in[((0,0,2690),(s*110*d[0],s*110*d[1],2800)),((s*110*d[0],s*110*d[1],2800),(s*135*d[0],s*135*d[1],3180))]]
LX=[schuif(x*1000,17450,0) for x in(-42,-28,-14,0,14,28,42)]; reeks('Perronlantaarn - paal',comp([lp]+beug),LX,E_+'/Perrons','gietijzer')
reeks('Perronlantaarn - kap',draai([(0,3400),(185,3190),(200,3160),(180,3165),(170,3185),(0,3380)][::-1] if False else [(0,3165),(195,3165),(200,3200),(120,3300),(105,3420),(70,3440),(70,3560),(85,3580),(60,3640),(0,3650)]),LX,E_+'/Perrons','gietijzer'); reeks('Perronlantaarn - lamp',Part.makeSphere(75,V(0,0,3110)),LX,E_+'/Perrons','lamp')
# ================================================================ hoeken: stijl en plint rond de uitwendige hoeken, voet van de uitbouw
def hoek(nm,g,l,zt):
    q=lambda x,y,sx,sy,e,z0,z1: bx(min(x,x+sx*e),max(x,x+sx*e),min(y,y+sy*e),max(y,y+sy*e),z0,z1)
    zet(nm+' - hoekstijlen',comp([q(*c,.045,.30,zt) for c in l]),g,'stijl'); zet(nm+' - hoekplint',comp([q(*c,.07,0,.30) for c in l]),g,'plintsteen')
for e,nm in((-1,'Noordelijk eindgebouw'),(1,'Zuidelijk eindgebouw')): hoek(nm,A_+'/'+nm,[(e*HX+s*HB,y,s,k) for s in(-1,1) for y,k in((YF,-1),(YR,1))],7.60)
hoek('Risalieten',B_+'/Risalieten',[(e*PX+s*o8,-.80,s,-1) for e in(-1,1) for s in(-1,1)],5.42); hoek('Portaal',C_+'/Portaal',[(XP+s*PH,YP,s,-1) for s in(-1,1)],5.0)
zet('Uitbouw - fundering',comp([bx(-HXI,HXI,YG-.07,-.9,-.25,0),bx(XP-PH-.07,XP+PH+.07,YP-.07,YG,-.25,0),bx(3.03,x1+.6,YP+.2,YG,-.25,0)]),C_+'/Glazen voorgevel','plintsteen')
# ================================================================ herhaalde onderdelen plaatsen
def per(l):
    d={}
    for g,*m in l: d.setdefault(g,[]).append(m)
    return d.items()
kap=lambda g:g.split('/')[0][0]+' '+g.split('/')[1]
TN={}
for (ty,g),m in PL.items(): TN.setdefault((ty,g.split('/')[0]),[]).extend(m)
for (ty,h),m in TN.items():
    for d,s,k in TYPE[ty]: reeks('%s (%s) - %s'%(ty,h[0],d),s,m,h+'/Ramen en deuren',k)
kr=comp([draai([(0,0),(42,0),(42,20),(20,34),(17,62),(44,88),(50,112),(34,140),(12,158),(0,178)],6)])
for g,m in per(KROON): reeks('Kroontjes - '+kap(g),kr,[q[0] for q in m],g,'lijstwit')
pi_=lambda k:draai([(r*k,z*k) for r,z in((0,0),(150,0),(150,60),(110,90),(100,300),(135,340),(135,380),(60,430),(45,520),(80,570),(80,620),(40,660),(34,760),(62,800),(62,850),(26,890),(20,1100),(38,1130),(38,1160),(14,1190),(6,2050),(0,2060))])
for g,m in per(PIR): reeks('Pironen - '+kap(g),pi_(1.),[schuif(x*1000,y*1000,z*1000) for x,y,z,k in m],g,'lijstwit',[V(k,k,k) for *_,k in m])
sc=comp([bx(-.43,.43,-.29,.29,0,1.18),bx(-.46,.46,-.32,.32,1.15,1.25)]+[bx(a-.022,a+.022,b-.022,b+.022,1.25,1.58) for a in(-.31,.31) for b in(-.27,.27)])      # [F] vier staanders onder het dakje
sk=comp([bx(-.56,.56,-.38,.38,1.58,1.605),veelvlak([[(-420,-280,1605),(420,-280,1605),(420,280,1605),(-420,280,1605)][::-1],[(-420,-280,1605),(420,-280,1605),(0,0,1700)],[(420,-280,1605),(420,280,1605),(0,0,1700)],[(420,280,1605),(-420,280,1605),(0,0,1700)],[(-420,280,1605),(-420,-280,1605),(0,0,1700)]]),draai([(0,1680),(35,1690),(25,1730),(75,1770),(85,1810),(55,1855),(18,1880),(0,1920)])])
for g,m in per(SCH):
    ms=[schuif(x*1000,y*1000,z*1000)*kwart(k) for x,y,z,k in m]; reeks('Schoorsteen - '+kap(g),sc,ms,g,'schoorsteen'); reeks('Schoorsteenkap - '+kap(g),sk,ms,g,'zinkdak')
LU=V(0,-800,0); rl=[(0,-60),(28,-45),(34,-15),(20,15),(20,130),(60,150),(125,165),(125,185),(0,195)]      # [F] arm 0,8 m, kop rond 0,56, glas 0,49 hoog
lt=comp([box(-45,45,-25,5,-150,240),buis((0,0,170),(0,-800,170),22),buis((0,0,-100),(0,-340,165),18),buis((0,-800,150),(0,-800,290),20),draai([(r,z+270) for r,z in rl]).translated(LU),draai([(0,925),(285,925),(292,950),(250,985),(150,1050),(95,1075),(95,1130),(110,1140),(60,1170),(28,1200),(34,1225),(0,1290)]).translated(LU)]+[buis((118*math.cos(a),-800+118*math.sin(a),455),(258*math.cos(a),-800+258*math.sin(a),930),11) for a in[i*math.pi/3 for i in range(6)]]); lg=Part.makeCone(108,246,470,V(0,-800,458))
for g,m in per(LAN): ms=[P3(n,x,y,z) for x,y,z,n in m]; reeks('Wandlantaarn - '+kap(g),lt,ms,g,'gietijzer'); reeks('Wandlantaarn glas - '+kap(g),lg,ms,g,'glas'); reeks('Wandlantaarn brander - '+kap(g),Part.makeCylinder(30,200,V(0,-800,480)),ms,g,'lamp')
for g,m in per(HWA): zet('Regenpijpen - '+kap(g),comp([cyl(x,y,.08,z,.045) for x,y,z in m]+[cyl(x,y,h,h+.05,.062) for x,y,z in m for h in(.6,2.4,z-.6)]),g,'stijl')
opslaan()
