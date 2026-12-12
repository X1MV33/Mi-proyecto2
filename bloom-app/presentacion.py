import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
D=sys.argv[1]
PAPER=(238,229,214)
def onpaper(im):
    # fuera del celular: multiplicar con el color papel (el blanco se vuelve papel y la sombra se conserva)
    mul=ImageChops.multiply(im,Image.new('RGB',im.size,PAPER))
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((32,38,868,1782),radius=132,fill=255)
    return Image.composite(im,mul,m)
ims=[onpaper(Image.open(f'{D}/bloom_{n}.png').convert('RGB').crop((150,150,1050,1970))) for n in ('beans','brew','notes','me')]
w,h=ims[0].size; gap=40; pad=110
W=pad*2+w*4+gap*3; H=h+pad*2+120
c=Image.new('RGB',(W,H),'#EEE5D6'); d=ImageDraw.Draw(c)
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',38)
except: F=ImageFont.load_default()
for i,im in enumerate(ims):
    c.paste(im,(pad+i*(w+gap),pad))
    lab=['BEANS','BREW','NOTES','ME'][i]
    tw=d.textlength(lab,font=F); d.text((pad+i*(w+gap)+(w-tw)/2,pad+h+40),lab,fill='#3F7A4A',font=F)
c.save(f'{D}/bloom_presentacion.png',optimize=True)
print('presentacion',c.size)
