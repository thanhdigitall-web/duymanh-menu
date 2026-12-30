"""Chay sau khi sua gia/mon trong index.html:  python3 tools/prerender.py
Ghi san noi dung menu + du lieu co cau truc vao HTML de Google va cac cong cu AI doc duoc ngay."""
import json, re, pathlib
from playwright.sync_api import sync_playwright
P=pathlib.Path(__file__).resolve().parent.parent/'index.html'
IDS=['banquetGrid','featuredGrid','tbl-heorung','tbl-monnong','tbl-douong','tbl-dacsan','tbl-bede','tbl-gavit','certGrid','awardsRibbon']
SITE='https://heorungduymanh.com/'
src=P.read_text()
for i in IDS:   # xoa ban ghi san cu
    src=re.sub(r'(id="%s"[^>]*>)<!--pre-->.*?<!--/pre-->'%i,r'\1',src,flags=re.S)
P.write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    g=b.new_page(); g.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
    g.goto(P.as_uri(),wait_until='domcontentloaded')
    html={i:g.evaluate('i=>document.getElementById(i).innerHTML',i) for i in IDS}
    groups=g.evaluate('MENU_GROUPS'); b.close()
for i,h in html.items():
    h='\n'.join(l.strip() for l in h.splitlines() if l.strip())
    src,n=re.subn(r'(id="%s"[^>]*>)(\s*<!--(?!pre).*?-->\s*)?'%i,lambda m:m.group(1)+'<!--pre-->'+h+'<!--/pre-->',src,count=1,flags=re.S)
    assert n==1,i
names={'heorung':'Thịt heo rừng tươi sống','dacsan':'Đặc sản chế biến và quà biếu heo rừng','monnong':'Món ngon từ thịt heo rừng','bede':'Thịt bê cỏ và dê núi','gavit':'Gà, vịt, thỏ thả vườn','douong':'Đồ uống phục vụ tiệc'}
def item(x):
    d={'@type':'MenuItem','name':x['name']}
    if x.get('sub'): d['description']=x['sub']
    if x.get('price'): d['offers']={'@type':'Offer','price':x['price'],'priceCurrency':'VND','description':'Giá / '+x['unit']}
    return d
biz={'@type':'FoodEstablishment','@id':SITE+'#business','name':'Thực Phẩm Sạch Duy Mạnh','alternateName':['Duy Mạnh Foods','Heo Rừng Duy Mạnh'],
 'legalName':'Công ty Cổ phần Sản xuất - Thương mại Duy Mạnh','taxID':'0402243789','url':SITE,'logo':SITE+'icon-192.png','image':SITE+'og-image.jpg',
 'description':'Thịt heo rừng, đặc sản chế biến và dịch vụ nhận nấu tiệc tận nơi tại Đà Nẵng.','telephone':'+84934486779','email':'cskh@thucphamsachduymanh.com',
 'address':{'@type':'PostalAddress','streetAddress':'Thửa đất 47, tờ bản đồ 20, Tổ dân phố Đại La, Phường Hòa Khánh','addressLocality':'Đà Nẵng','addressCountry':'VN'},
 'areaServed':{'@type':'City','name':'Đà Nẵng'},'hasMap':'https://maps.app.goo.gl/LctajBxkvX4bgYSR6',
 'openingHoursSpecification':{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],'opens':'07:00','closes':'22:00'},
 'sameAs':['https://thucphamsachduymanh.com/','https://www.facebook.com/Th%E1%BB%B1c-Ph%E1%BA%A9m-S%E1%BA%A1ch-%C4%90%C3%A0-N%E1%BA%B5ng-61567408111343/'],
 'hasMenu':{'@type':'Menu','name':'Menu heo rừng Duy Mạnh','inLanguage':'vi','hasMenuSection':[{'@type':'MenuSection','name':names[k],'hasMenuItem':[item(x) for x in v if x.get('id')]} for k,v in groups.items()]}}
ld={'@context':'https://schema.org','@graph':[{'@type':'WebSite','@id':SITE+'#website','url':SITE,'name':'Heo Rừng Duy Mạnh','inLanguage':'vi','publisher':{'@id':SITE+'#business'}},biz]}
tag='<script type="application/ld+json" id="ld">'+json.dumps(ld,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
src=re.sub(r'<script type="application/ld\+json" id="ld">.*?</script>',lambda m:tag,src,flags=re.S)
P.write_text(src); print('OK',len(src))
