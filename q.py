import json,urllib.request,urllib.parse,time,io,os
from PIL import Image
Q={'building':'wooden toy blocks','games':'jigsaw puzzle','health':'stethoscope','soup':'vegetable soup bowl','begin':'open door entrance','work':'laptop coffee desk','evening':'candle dinner table','rest':'cup of tea book','plan':'calendar planner','watch':'wristwatch','sun':'sunflower','houses':'suburban houses street','gate':'garden gate flowers','shoes':'children shoes','heart':'heart hands','teapot':'teapot cups','laundry':'folded towels','phone':'telephone handset','blanket':'teddy bear blanket','note':'writing in notebook pen','meet':'coffee table two cups','milk':'glass of milk','window':'window flowers light','handsfam':'hands together family','clock':'alarm clock','mail':'envelopes mail','check':'checklist clipboard'}
H={'User-Agent':'care-site-photos/1.0 (https://github.com/markacademic100-bot/joys-care)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read()
os.makedirs('d',exist_ok=True)
for n,q in Q.items():
    got=0
    for extra in [' haswbstatement:P275=Q6938433','']:
        if got>=4: break
        u='https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=50&prop=imageinfo&iiprop=url|size|mime|extmetadata&iiurlwidth=960&gsrsearch='+urllib.parse.quote(q+' filetype:bitmap'+extra)
        try: pages=sorted(json.loads(get(u)).get('query',{}).get('pages',{}).values(),key=lambda p:p['index'])
        except Exception as e: print(q,e);pages=[]
        for p in pages:
            if got>=4: break
            i=p['imageinfo'][0];lic=i['extmetadata'].get('LicenseShortName',{}).get('value','')
            if i['mime']!='image/jpeg' or i['width']<i['height']*1.2 or i['width']<900 or not ('CC0' in lic or 'Public domain' in lic): continue
            try:
                im=Image.open(io.BytesIO(get(i['thumburl']))).convert('RGB');im.thumbnail((800,800));im.save(f'd/{n}-{got}.jpg',quality=78);got+=1;time.sleep(1)
            except Exception as e: time.sleep(5)
    print(n,got,flush=True)
