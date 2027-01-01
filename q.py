import json,urllib.request,urllib.parse,time,io,os
from PIL import Image
Q={'Art time':'crayons drawing','Building':'lego bricks','Stories':'children book','Songs':'xylophone toy','Meals':'healthy lunch vegetables','Snacks':'sliced fruit bowl','Allergies':'peanuts','Emergency contacts':'holding smartphone','Health needs':'stethoscope','Updates':'texting phone coffee','Light meals':'soup bowl','Reminders':'alarm clock','Small tasks':'folding laundry','Conversation':'friends talking coffee','Games':'jigsaw puzzle','Short walks':'walking path park','Tell us':'writing notebook','Meet':'handshake','Begin':'front door','Workdays':'laptop desk','Evenings out':'dinner candles','Time for you':'relaxing tea book','Reliable':'wrist watch','Kind':'holding hands','Safety first':'first aid kit','Open talk':'two coffee cups','Grow':'seedling hands','Community':'neighbourhood houses','Reliable and responsible':'calendar planner','Flexible scheduling':'desk calendar','Clear communication':'telephone','Happiness comes first':'sunflower',
'What should my child wear?':'children shoes','Can my child bring a favourite toy?':'teddy bear','My child is shy. What happens?':'stuffed toy rabbit','Can I pack food from home?':'lunch box','What about allergies?':'glass of milk bread','Who can collect my child?':'school backpack','What if my child feels unwell?':'thermometer','How is the help planned?':'checklist pen','Is this medical care?':'pill organizer','Can family suggest activities?':'photo album','What should be ready at home?':'living room','Can the days change?':'wall clock','What affects the price?':'calculator','How do I get a price?':'envelope letter','Who is this for?':'family hands','How do we begin?':'open gate','What can families expect?':'warm home window','What matters most to us?':'heart shape hands'}
os.makedirs('c',exist_ok=True);H={'User-Agent':'care-site/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read()
names=list(Q)
def search(q,extra):
    for attempt in range(3):
        try:
            r=json.loads(get('https://api.openverse.org/v1/images/?page_size=10&license=cc0,pdm&category=photograph&q='+urllib.parse.quote(q)+extra))['results'];time.sleep(13);return r
        except Exception as e: print(q,e,flush=True);time.sleep(75)
    return []
for n,t in enumerate(names):
    got=sum(os.path.exists(f'c/{n:02d}-{k}.jpg') for k in range(3))
    if got: continue
    for extra in ['&source=stocksnap,rawpixel','']:
        if got: break
        for x in search(Q[t],extra):
            if got>=2: break
            try:
                im=Image.open(io.BytesIO(get(x['url']))).convert('RGB')
                if im.width<500 or im.width<im.height: continue
                im.thumbnail((800,800));im.save(f'c/{n:02d}-{got}.jpg',quality=78);got+=1
            except Exception: pass
    print(n,t,got,flush=True)
json.dump(names,open('c/names.json','w'))
