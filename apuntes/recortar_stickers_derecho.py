import cv2,numpy as np,sys
from scipy import ndimage as ndi
from PIL import Image
U='/root/.claude/uploads/2886d33e-b879-5f33-ac9f-3d8612fe75ae/'
def load(f):
    im=cv2.imread(U+f);return im
def remove_wm(im):
    m=np.zeros(im.shape[:2],np.uint8)
    roi=im[20:115,15:600];w=(roi.min(axis=2)>185)
    m[20:115,15:600]=w.astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((9,9),np.uint8))
    r=cv2.inpaint(im,m,7,cv2.INPAINT_TELEA)
    b=np.median(np.concatenate([im[-1],im[:,-1]]),axis=0)
    mm=m>0;g=r.astype(int);sat=g.max(2)-g.min(2);L=g.mean(2)
    r[mm&(sat<25)&(L>=236)]=[249,249,249]
    r[mm&(sat<25)&(L<236)]=b
    return r
MERGE={'pop':[(210,485,540,845)]}
def segment(im,bgtol,name,minarea=4000,split=0):
    h,w=im.shape[:2]
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
    # background color = median of border
    b=np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]);bg=np.median(b,axis=0)
    d=np.sqrt(((lab-bg)**2).sum(2))
    cand=d<bgtol
    l,_=ndi.label(cand)
    border=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])))-{0}
    bgm=np.isin(l,list(border))
    fg=~bgm
    fg=ndi.binary_opening(fg,iterations=2)
    fg=ndi.binary_fill_holes(fg)
    for (x1,y1,x2,y2) in MERGE.get(name,[]):
        sub=l[y1:y2,x1:x2]
        for v in np.unique(sub):
            if v==0 or v in border: continue
            cm=(l==v)
            if cm.sum()>800 and cm[y1:y2,x1:x2].sum()==cm.sum(): fg[cm]=False
    lab2,n=ndi.label(fg)
    out=[]
    for i,sl in enumerate(ndi.find_objects(lab2)):
        if sl is None:continue
        m=(lab2[sl]==i+1)
        if m.sum()<minarea:continue
        if split and m.sum()>120000:
            e=ndi.binary_erosion(m,iterations=split);sl2,k=ndi.label(e)
            sizes=ndi.sum(e,sl2,range(1,k+1))
            keep=[j+1 for j,z in enumerate(sizes) if z>1500]
            if len(keep)>1:
                seeds=np.isin(sl2,keep)*sl2
                _,ind=ndi.distance_transform_edt(seeds==0,return_indices=True)
                own=seeds[ind[0],ind[1]]*m
                for j in keep:
                    mj=own==j;ys,xs=np.nonzero(mj)
                    s2=(slice(sl[0].start+ys.min(),sl[0].start+ys.max()+1),slice(sl[1].start+xs.min(),sl[1].start+xs.max()+1))
                    out.append((s2,mj[ys.min():ys.max()+1,xs.min():xs.max()+1]))
                continue
        out.append((sl,m))
    for (x1,y1,x2,y2) in MERGE.get(name,[]):
        ins=[o for o in out if o[0][1].start>=x1 and o[0][0].start>=y1 and o[0][1].stop<=x2 and o[0][0].stop<=y2]
        if len(ins)>1:
            big=np.zeros((y2-y1,x2-x1),bool)
            for sl,m in ins: big[sl[0].start-y1:sl[0].stop-y1,sl[1].start-x1:sl[1].stop-x1]|=m
            ys,xs=np.nonzero(big)
            out=[o for o in out if not any(o is i for i in ins)]
            out.append(((slice(y1+ys.min(),y1+ys.max()+1),slice(x1+xs.min(),x1+xs.max()+1)),big[ys.min():ys.max()+1,xs.min():xs.max()+1]))
    out.sort(key=lambda t:(t[0][0].start//150,t[0][1].start))
    res=[]
    for k,(sl,m) in enumerate(out):
        crop=im[sl];a=(m*255).astype(np.uint8)
        a=cv2.GaussianBlur(a,(3,3),0)
        rgba=np.dstack([cv2.cvtColor(crop,cv2.COLOR_BGR2RGB),a])
        p=Image.fromarray(rgba);p.thumbnail((420,420),Image.LANCZOS)
        fn='%s_%02d.webp'%(name,k);p.save(fn,'WEBP',quality=88);res.append((fn,sl[1].start,sl[0].start,p.size))
    return res
a=remove_wm(load('489e109e-image.jpg'));b=remove_wm(load('6ce56a5e-image.jpg'));c=load('0b7f1e48-image.jpg')
for nm,im,tol in (('pop',a,5),('vintage',b,14),('gatito',c,20)):
    r=segment(im,tol,nm,split=(14 if nm=='pop' else 0))
    print(nm,len(r));[print(' ',x) for x in r]
