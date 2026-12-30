# Nen anh goc sang WebP, tao favicon va anh chia se
from PIL import Image, ImageDraw, ImageFont, ImageOps
import glob, os
for f in sorted(glob.glob('assets/*.png')+glob.glob('assets/*.jpg')):
    im=ImageOps.exif_transpose(Image.open(f))
    im=im.convert('RGBA' if im.mode in('RGBA','P','LA') else 'RGB')
    cap=1000 if 'cert-' not in f else 900
    im.thumbnail((cap,cap),Image.LANCZOS)
    im.save(f.rsplit('.',1)[0]+'.webp',quality=90 if 'cert-' in f or 'logo' in f else 80,method=6)
logo=Image.open('assets/logo.png').convert('RGBA')
print(logo.size)
mark=logo.crop((5,32,333,360)) if logo.size[0]>900 else logo.crop((0,0,logo.size[1],logo.size[1]))
bg=Image.new('RGBA',(mark.width+24,)*2,(255,255,255,255)); bg.alpha_composite(mark,(12,12))
for s,n in((48,'favicon-48.png'),(192,'icon-192.png'),(180,'apple-touch-icon.png')): bg.convert('RGB').resize((s,s),Image.LANCZOS).save(n)
bg.resize((48,48),Image.LANCZOS).save('favicon.ico',sizes=[(16,16),(32,32),(48,48)])
