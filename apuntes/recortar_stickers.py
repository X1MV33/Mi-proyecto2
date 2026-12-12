import numpy as np, cv2, json, os
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
U='/root/.claude/uploads/2886d33e-b879-5f33-ac9f-3d8612fe75ae/'
OUT='/home/user/Mi-proyecto2/apuntes/stk/'
os.makedirs(OUT,exist_ok=True)
for f in os.listdir(OUT): os.remove(OUT+f)
F=dict(ios1='f8a73f1b',ios2='4ee76d5d',ios3='d271659f',collage='1bb47afe',estrellas='61d84724',n2027='b4d2c748',esquinas='08a4e062',animal='dfbbdbca',papeles='2661dc20',dias='5fad93f5',letras='fdea324b',cera='5d29e1b5',gato='b33422f3')
load=lambda n: np.array(Image.open(U+F[n]+'-image.jpg').convert('RGB')).astype(np.int16)
man=[]
def bgof(im):
  b=np.concatenate([im[:4].reshape(-1,3),im[-4:].reshape(-1,3),im[:,:4].reshape(-1,3),im[:,-4:].reshape(-1,3)]);return np.median(b,0)
def fgmask(im,t,bg=None,ex=()):
  bg=bgof(im) if bg is None else bg
  near=np.abs(im-bg).max(2)<=t
  for x0,y0,x1,y1 in ex: near[y0:y1,x0:x1]=True
  lb,_=ndi.label(near);edge=set(np.unique(np.concatenate([lb[0],lb[-1],lb[:,0],lb[:,-1]])))-{0}
  m=~np.isin(lb,list(edge));return ndi.binary_fill_holes(m)
def save(cat,rgb,alpha):
  ys,xs=np.where(alpha>8)
  if len(ys)==0: return
  y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
  im=Image.fromarray(np.dstack([rgb[y0:y1,x0:x1].astype(np.uint8),alpha[y0:y1,x0:x1].astype(np.uint8)]),'RGBA')
  im.thumbnail((420,420),Image.LANCZOS)
  k=sum(1 for m in man if m['c']==cat);fn=f'{cat}_{k:02d}.webp'
  im.save(OUT+fn,'WEBP',quality=82,method=6)
  man.append({'c':cat,'f':fn,'w':im.width,'h':im.height})
def soft(m,dil=0):
  m=m.astype(np.uint8)
  if dil: m=cv2.dilate(m,np.ones((dil*2+1,dil*2+1),np.uint8))
  return (cv2.GaussianBlur(m.astype(np.float32),(3,3),0)*255)
def auto(n,cat,t,mina,dil,ex=(),drop=(),group=None,split=0,region=None):
  im=load(n)
  if region: x0,y0,x1,y1=region;im=im[y0:y1,x0:x1]
  m=fgmask(im,t,ex=ex)
  m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool)
  if split:
    er=cv2.erode(m.astype(np.uint8),np.ones((split,split),np.uint8))
    seeds,ns=ndi.label(er)
    _,(iy,ix)=ndi.distance_transform_edt(seeds==0,return_indices=True)
    lab=seeds[iy,ix]*m
  elif group is not None:
    gl,_=ndi.label(cv2.dilate(m.astype(np.uint8),np.ones(group,np.uint8)));lab=gl*m
  else: lab,_=ndi.label(m)
  objs=ndi.find_objects(lab);items=[]
  for i,sl in enumerate(objs):
    if sl is None: continue
    c=lab==i+1
    if c.sum()<mina: continue
    items.append((sl[0].start,sl[1].start,c))
  items.sort(key=lambda r:(r[0]//60,r[1]))
  for k,(y,x,c) in enumerate(items):
    if k in drop: continue
    save(cat,im,soft(c,dil))
def rr(n,cat,box,r=8):
  im=load(n);x0,y0,x1,y1=box;w,h=x1-x0,y1-y0
  S=4;mk=Image.new('L',(w*S,h*S),0);ImageDraw.Draw(mk).rounded_rectangle([0,0,w*S-1,h*S-1],r*S,fill=255)
  a=np.zeros(im.shape[:2]);a[y0:y1,x0:x1]=np.array(mk.resize((w,h),Image.LANCZOS))
  save(cat,im,a)
def cell_largest(n,cat,box,t=16,dil=2):
  im=load(n);x0,y0,x1,y1=box;sub=im[y0:y1,x0:x1]
  m=fgmask(sub,t,bg=np.array([255,255,255]))
  lab,k=ndi.label(m)
  if not k: return
  sizes=ndi.sum(m,lab,range(1,k+1));c=lab==(np.argmax(sizes)+1)
  save(cat,sub,soft(c,dil))
# ---- iPhone
auto('ios1','iphone',22,1500,2,drop=(7,8,10))
rr('ios1','iphone',(296,640,436,754),10)   # folder
rr('ios1','iphone',(64,826,388,928),10)    # messages
auto('ios2','iphone',12,900,2,ex=[(0,0,868,110),(0,1180,868,1280)],drop=(0,6,8,9,11,12,13,14,16,18,19,20,21,22,24))
for b,r in [((264,394,420,436),12),((248,437,398,476),10),((483,377,578,497),6),((262,565,398,700),6),((467,575,586,690),10),((664,575,783,690),10),((73,738,192,890),4),((479,770,574,890),6),((627,815,822,846),4),((50,997,221,1070),8),((267,995,400,1075),8),((444,963,625,1103),6)]: rr('ios2','iphone',b,r)
for b,r in [((523,408,913,530),14),((66,590,538,665),8),((62,1008,472,1252),14),((568,888,942,1247),10),((553,1282,955,1342),14)]: rr('ios3','iphone',b,r)
auto('ios3','iphone',14,1500,2,ex=[(0,0,1000,230),(0,1390,1000,1500)],drop=(2,3,4,10,11,12,13,14,16))
# ---- others
auto('collage','collage',14,700,3,split=13)
auto('estrellas','estrellas',14,900,3,ex=[(0,0,620,130)],drop=(2,3))
auto('animal','estrellas',14,3000,3)
auto('n2027','numeros',14,3000,3,ex=[(0,0,400,110)])
auto('esquinas','esquinas',14,3000,2,ex=[(0,0,620,130)])
auto('papeles','papeles',14,3000,2)
auto('dias','dias',14,600,3,group=(9,61))
rows=[(1000,1195,7),(1225,1430,7),(1455,1660,7),(1690,1915,5)]
for y0,y1,nc in rows:
  x0,x1=(30,1040) if nc==7 else (30,1040)
  cw=(x1-x0)/nc
  for i in range(nc): cell_largest('letras','letras',(int(x0+i*cw),y0,int(x0+(i+1)*cw),y1))
auto('cera','cera',16,1500,2,ex=[(0,0,620,130)],drop=(0,2,3,7,15,27,32,33,34,35,36,37))
auto('gato','gato',10,3000,3)
json.dump(man,open(OUT+'index.json','w'))
from collections import Counter;print(Counter(m['c'] for m in man), sum(os.path.getsize(OUT+m['f']) for m in man)//1024,'KB')
# review sheets
for cat in sorted(set(m['c'] for m in man)):
  L=[m for m in man if m['c']==cat];cols=8;cw=130;rows_=(len(L)+cols-1)//cols
  cs=Image.new('RGB',(cols*cw,rows_*(cw+14)),(60,160,90));d=ImageDraw.Draw(cs)
  for k,m in enumerate(L):
    t=Image.open(OUT+m['f']);t.thumbnail((cw-8,cw-8));x=(k%cols)*cw;y=(k//cols)*(cw+14);cs.paste(t,(x+4,y+4),t);d.text((x+4,y+cw),str(k),fill=(255,255,255))
  cs.save(f'/tmp/claude-0/s/302860556611/scratchpad/rv_{cat}.png')
# ---- cleanup
dropmap={'iphone':{5,7,10,18,20,22,23,31,47},'collage':{24,25,34}}
keep=[]
for cat in dict.fromkeys(m['c'] for m in man):
  L=[m for m in man if m['c']==cat]
  for k,m in enumerate(L):
    if k in dropmap.get(cat,()): os.remove(OUT+m['f'])
    else: keep.append(m)
man[:]=keep
rr('ios1','iphone',(176,344,464,600),12)
json.dump(man,open(OUT+'index.json','w'))
print(Counter(m['c'] for m in man),len(man))
