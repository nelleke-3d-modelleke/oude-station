import json,numpy as np,sys
v=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'fit2.json')); S=dict(A=(375,207),B=(375,239),D=(320,202),E=(320,209),F=(794,513))
def ray(k,u,w):
    a,p,c=v[k+'yaw'],v[k+'pit'],v[k+'rol']; f=np.array([np.sin(a),np.cos(a),0]); r=np.array([np.cos(a),-np.sin(a),0]); z=np.array([0,0,1.])
    F=f*np.cos(p)+z*np.sin(p); U=z*np.cos(p)-f*np.sin(p); r,U=r*np.cos(c)+U*np.sin(c),U*np.cos(c)-r*np.sin(c)
    return np.array([v[k+'X'],v[k+'Y'],v[k+'Z']]),F+r*(u-S[k][0])/v[k+'f']-U*(w-S[k][1]-v[k+'sv'])/v[k+'f']
def grond(k,u,w,z=0): o,d=ray(k,u,w); return o+d*(z-o[2])/d[2]
def lang(k,u,w0,w1):          # persoon: voeten (u,w0), kruin w1
    p=grond(k,u,w0); o,d=ray(k,u,w1); t=np.hypot(*(p-o)[:2])/np.hypot(*d[:2]); return (o+d*t)[2]
if __name__=='__main__':
    a,b=grond('F',30,935),grond('F',1560,717); c,d=grond('F',30,985),grond('F',1560,745); n=np.array([-(b-a)[1],(b-a)[0]])/np.hypot(*(b-a)[:2])
    print('rails',a[:2].round(2),b[:2].round(2),c[:2].round(2),d[:2].round(2),'afstand',abs((c-a)[:2]@n).round(3),abs((d-a)[:2]@n).round(3))
    print('man',lang('F',657,812,680).round(2),'man met kind',lang('F',893,905,738).round(2)); print('E personen',lang('E',228,261,223).round(2),lang('E',244,261,228).round(2)); print('A',lang('A',417,332,292).round(2),lang('A',438,329,293).round(2)); print('B vrouw',lang('B',318,400,358).round(2),lang('B',437,414,367).round(2))
    a,b=grond('E',0,403),grond('E',420,268.5); c,d=grond('E',40,417),grond('E',500,268); n=np.array([-(b-a)[1],(b-a)[0]])/np.hypot(*(b-a)[:2]); print('E spoor',a[:2].round(1),b[:2].round(1),abs((c-a)[:2]@n).round(3),abs((d-a)[:2]@n).round(3))
