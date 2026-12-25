"""Haalt de referentiefoto's van Wikimedia Commons (origineel formaat) en schrijft bron en licentie naar commons.json."""
import json,os,time,urllib.request,urllib.parse
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/referentie'; UA={'User-Agent':'building-model-script/1.0'}
T=['HUA-162849-Gezicht op het SS station Bergen op Zoom te Bergen op Zoom.jpg','HUA-162850-Gezicht op het perron van het S.S.-station Bergen op Zoom te Bergen op Zoom.jpg','HUA-166266-Interieur van het N.S.-station Bergen op Zoom te Bergen op Zoom- wachtkamer 3e klasse.jpg','Carnaval in Bergen op Zoom. Aankomst van prins Nillis II op het station, Bestanddeelnr 923-2330.jpg']
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',titles='|'.join('File:'+t for t in T),prop='imageinfo',iiprop='url|size|extmetadata',format='json')); d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40)); M=[]
def haal(u):
    for w in(0,8,20,40):                         # Commons begrenst het aantal verzoeken
        time.sleep(w)
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
    raise SystemExit('Commons blijft weigeren (429)')
for p in d['query']['pages'].values():
    if 'imageinfo' not in p: print('ontbreekt',p['title']); continue
    i=p['imageinfo'][0]; e=i['extmetadata']; f=p['title'][5:15].strip().replace(' ','_')+'.jpg'; open(R+'/'+f,'wb').write(haal(i['url'])); M.append(dict(bestand=f,titel=p['title'],url=i['descriptionurl'],licentie=e.get('LicenseShortName',{}).get('value'),datum=e.get('DateTimeOriginal',{}).get('value'),beschrijving=e.get('ImageDescription',{}).get('value','')[:500])); print(f,i['width'],i['height'],M[-1]['datum'],M[-1]['beschrijving'][:300]); time.sleep(1)
json.dump(M,open(R+'/commons.json','w'),ensure_ascii=False,indent=1)
