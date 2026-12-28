import glob,os
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageCms
import io,pillow_heif; pillow_heif.register_heif_opener()
W,H=1080,1350
def F(k): 
    r=[p for p in glob.glob('/tmp/fonts/**/*.ttf',recursive=True) if p.endswith(k)]; return r[0]
HD=F('PlayfairDisplay_600SemiBold.ttf'); BD=F('Montserrat_500Medium.ttf')
def load(n):
    im=ImageOps.exif_transpose(Image.open(f'/tmp/ph/{n}.HEIC')); icc=im.info.get('icc_profile'); im=im.convert('RGB')
    if icc: im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(icc)),ImageCms.createProfile('sRGB'))
    if n.endswith('9325'):
        from PIL import ImageFilter
        bx=(2055,2410,2220,2490); im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(20)),bx)
    return im
def crop(im,y,z=1.0,x=.5,size=(W,H)):
    w,h=im.size; r=size[0]/size[1]; cw=min(w,h*r)/z; ch=cw/r
    l=(w-cw)*x; t=(h-ch)*y; return im.crop((int(l),int(t),int(l+cw),int(t+ch))).resize(size,Image.LANCZOS)
def wrap(d,t,f,w):
    out=[]
    for para in t.split('\n'):
        if not para: out.append(''); continue
        c=''
        for wd in para.split(' '):
            n=(c+' '+wd).strip()
            if d.textlength(n.replace('_',' '),font=f)>w: out.append(c); c=wd
            else: c=n
        out.append(c)
    return [x.replace('_',' ') for x in out]
S=[('CH/IMG_9374',.2,'bot','Якщо цього року вам не до_свята','Кілька слів на останній день грудня'),
('CH/IMG_9325',.2,'top','У_новий рік можна зайти тихо','Без тостів, без підсумків,\nбез обіцянок собі.\n\nМожна просто лягти спати.\nНовий рік настане й_так.'),
('CH/IMG_9364',.25,'bot','«Наче я_лишаю його в_старому році»','Так може відчуватися ця_ніч. Але любов не_закінчується разом із календарем.\n\nВона перейде цей міст із_вами.'),
('CH/IMG_9376',.2,'bot','Сьогодні світитиметься багато вікон','І_за_деякими з_них хтось теж мовчки думатиме про свою людину.\n\nВи_не_одні в_цій тиші.'),
('FR/IMG_9207',.75,'top','Для вашої людини є_місце і_цієї ночі','Свічка на столі. Ім’я, сказане вголос. Улюблена страва.\n\nА_може, нічого з_цього. Так теж можна.'),
('CH/IMG_9312',.35,'top','Нехай у_новому році буде','більше тихих ночей,\nлюдей, поруч із_якими не_треба вдавати,\nі_світла, яке не_вимагає від вас радіти.\n\nОбіймаю вас. Лариса Рибик')]
LT={'CH/IMG_9325':((214,228,246),150),'FR/IMG_9207':((250,244,234),235)}; SC={'CH/IMG_9312':70}
Z={'CH/IMG_9312':(1.12,.6),'CH/IMG_9374':(1.3,0),'CH/IMG_9325':(1.22,.75),'CH/IMG_9385':(1.18,1)}
if __name__=='__main__':
    O='/mnt/project-files/karuseli/2026-12-31-novyi-rik-tykho/svitlishyi/'; os.makedirs(O,exist_ok=True); prev=Image.new('RGB',(3*540,2*675))
    for i,(n,y,pos,h,b) in enumerate(S):
        z,x=Z.get(n,(1,.5)); im=crop(load(n),y,z,x); d=ImageDraw.Draw(im)
        fh=ImageFont.truetype(HD,86 if i==0 else 74); fb=ImageFont.truetype(BD,40)
        L=[(t,fh,98 if i==0 else 86) for t in wrap(d,h,fh,900)]+[('',fb,34)]+[(t,fb,56 if t else 26) for t in wrap(d,b,fb,890)]
        th=sum(x[2] for x in L); y0=H-th-125 if pos=='bot' else 110
        g=Image.new('L',(1,H)); 
        for yy in range(H):
            a=(yy-(y0-230))/230 if pos=='bot' else ((y0+th+230)-yy)/230
            g.putpixel((0,yy),int((LT[n][1] if n in LT else SC.get(n,195))*max(0,min(1,a))))
        im=Image.composite(Image.new('RGB',(W,H),LT[n][0] if n in LT else (14,18,32)),im,g.resize((W,H))); d=ImageDraw.Draw(im)
        yy=y0
        for t,f,s in L: d.text((90,yy),t,font=f,fill=(24,34,62) if n in LT else (255,246,228) if f is fh else (244,240,232)); yy+=s
        if n in LT:
            q=Image.new('L',(1,H)); [q.putpixel((0,k),int(170*max(0,(k-(H-190))/190)**.6)) for k in range(H-190,H)]
            im=Image.composite(Image.new('RGB',(W,H),(14,18,32)),im,q.resize((W,H))); d=ImageDraw.Draw(im)
        fs=ImageFont.truetype(BD,27)
        fy=H-68
        d.text((90,fy),'@larisa_rybyk',font=fs,fill=(235,225,205),stroke_width=1,stroke_fill=(20,20,30))
        if i<5: d.text((W-90,fy),'гортайте',font=fs,fill=(255,205,120),anchor='ra',stroke_width=1,stroke_fill=(20,20,30))
        im.save(f'{O}{i+1:02}.jpg',quality=93); prev.paste(im.resize((540,675)),(i%3*540,i//3*675))
    prev.save(O+'vsi-slaidy.jpg',quality=90)
