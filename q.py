import json,urllib.request,urllib.parse,time,io,os
from PIL import Image
Q={'Art time':'crayons drawing','Building':'lego bricks','Stories':'children book','Songs':'xylophone toy','Meals':'healthy lunch vegetables','Snacks':'sliced fruit bowl','Allergies':'peanuts','Emergency contacts':'holding smartphone','Health needs':'stethoscope','Updates':'texting phone coffee','Light meals':'soup bowl','Reminders':'alarm clock','Small tasks':'folding laundry','Conversation':'friends talking coffee','Games':'jigsaw puzzle','Short walks':'walking path park','Tell us':'writing notebook','Meet':'handshake','Begin':'front door','Workdays':'laptop desk','Evenings out':'dinner candles','Time for you':'relaxing tea book','Reliable':'wrist watch','Kind':'holding hands','Safety first':'first aid kit','Open talk':'two coffee cups','Grow':'seedling hands','Community':'neighbourhood houses','Reliable and responsible':'calendar planner','Flexible scheduling':'desk calendar','Clear communication':'telephone','Happiness comes first':'sunflower',
'What should my child wear?':'children shoes','Can my child bring a favourite toy?':'teddy bear','My child is shy. What happens?':'stuffed toy rabbit','Can I pack food from home?':'lunch box','What about allergies?':'glass of milk bread','Who can collect my child?':'school backpack','What if my child feels unwell?':'thermometer','How is the help planned?':'checklist pen','Is this medical care?':'pill organizer','Can family suggest activities?':'photo album','What should be ready at home?':'living room','Can the days change?':'wall clock','What affects the price?':'calculator','How do I get a price?':'envelope letter','Who is this for?':'family hands','How do we begin?':'open gate','What can families expect?':'warm home window','What matters most to us?':'heart shape hands'}
os.makedirs('c',exist_ok=True);H={'User-Agent':'care-site/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read()
names=list(Q)
def search(q):
    u='https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=25&prop=imageinfo&iiprop=url|size|mime|extmetadata&iiurlwidth=960&gsrsearch='+urllib.parse.quote(q+' filetype:bitmap haswbstatement:P275=Q6938433')
    try: return sorted(json.loads(get(u)).get('query',{}).get('pages',{}).values(),key=lambda p:p['index'])
    except Exception as e: print(q,e);return []
H={'User-Agent':'care-site-photos/1.0 (https://github.com/markacademic100-bot/joys-care)'}
for n,t in enumerate(names):
    if n<8: continue
    got=0
    for p in search(Q[t]):
        if got>=3: break
        i=p['imageinfo'][0];lic=i['extmetadata'].get('LicenseShortName',{}).get('value','')
        if i['mime']!='image/jpeg' or i['width']<i['height'] or i['width']<700 or not ('CC0' in lic or 'Public domain' in lic): continue
        try:
            im=Image.open(io.BytesIO(get(i['thumburl']))).convert('RGB');im.thumbnail((800,800));im.save(f'c/{n:02d}-{got}.jpg',quality=78);got+=1;time.sleep(1)
        except Exception as e: print(e);time.sleep(5)
    print(n,t,got,flush=True)
json.dump(names,open('c/names.json','w'))
