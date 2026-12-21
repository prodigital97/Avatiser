"""Cutouts of the four packshots (prod/p1..p4.png -> gfx/c1..c4.png). Run from the work directory. White-on-white parts (serum dropper, clear cap, sunscreen cap shadow) use hand-drawn outlines."""
# clean cutouts from the brand's white-ground packshots
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
def key(p,thr):
    im=Image.open(p).convert('RGB');a=np.asarray(im).astype(float)
    bg=a.min(2)>thr;lab,n=nd.label(bg);edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    fg=~np.isin(lab,list(edge));l,n=nd.label(fg);sz=nd.sum(fg,l,range(1,n+1));fg=nd.binary_fill_holes(l==(np.argmax(sz)+1));return im,fg
def save(im,fg,o):
    fg=nd.binary_erosion(fg,iterations=2);m=Image.fromarray((fg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    im=im.convert('RGBA');im.putalpha(m);im=im.crop(m.getbbox());im.save(o);print(o,im.size)
im,fg=key('prod/p1.png',246);save(im,fg,'gfx/c1.png')
im=Image.open('prod/p3.png').convert('RGB');a=np.asarray(im).astype(int);dk=a.max(2)<90
l,n=nd.label(nd.binary_closing(dk,iterations=6));k=np.argmax(nd.sum(dk,l,range(1,n+1)))+1;b=nd.binary_fill_holes(l==k)
ys=np.where(b.any(1))[0];m=np.zeros_like(b)
for y in ys:
    x=np.where(b[y])[0];m[y,x.min():x.max()+1]=1
np.save('gfx/m3.npy',m)
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
def fin(im,m,o):
    m=m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2));im=im.convert('RGBA');im.putalpha(m);im=im.crop(m.point(lambda v:255*(v>20)).getbbox());im.save(o);print(o,im.size)
im=Image.open('prod/p2.png').convert('RGB');m=Image.new('L',im.size);d=ImageDraw.Draw(m)
d.rounded_rectangle((427,372,570,640),70,fill=255);d.polygon([(427,560),(570,560),(574,605),(597,658),(401,658),(424,605)],fill=255)
d.polygon([(340,662),(352,656),(645,656),(656,662),(663,898),(344,898)],fill=255)
d.polygon([(300,900),(320,895),(690,895),(708,903),(718,920),(722,950),(725,1010),(737,1140),(751,1270),(768,1500),(779,1650),(780,1690),(768,1712),(735,1727),(660,1741),(560,1747),(440,1747),(330,1741),(262,1726),(228,1708),(220,1688),(220,1650),(225,1550),(235,1420),(250,1230),(265,1100),(271,1000),(273,940),(280,915)],fill=255)
fin(im,m,'gfx/c2.png')
im=Image.open('prod/p3.png').convert('RGB');b=np.load('gfx/m3.npy').copy();b[750:]=0
m=Image.fromarray((b*255).astype(np.uint8));d=ImageDraw.Draw(m)
d.polygon([(438,740),(440,948),(447,957),(470,965),(500,967),(530,965),(555,957),(562,948),(564,740)],fill=255);fin(im,m,'gfx/c3.png')
im=Image.open('prod/p4.png').convert('RGB');a=np.asarray(im);from scipy import ndimage as nd
bg=a.min(2)>246;l,n=nd.label(bg);fg=l!=l[0,0];fg=nd.binary_fill_holes(fg);fg[1862:]=0
m=Image.fromarray((fg*255).astype(np.uint8));ImageDraw.Draw(m).polygon([(247,1855),(248,1875),(253,1892),(263,1907),(290,1917),(400,1926),(590,1926),(700,1917),(726,1905),(737,1888),(741,1870),(742,1855)],fill=255);fin(im,m,'gfx/c4.png')
