"""Face distance to model H (lower is closer). Usage: face_match.py IMAGE... Needs pip dlib-bin and the .dat files from the face_recognition_models 0.3.0 PyPI archive in FACE_MODELS.
On this project: other casting women 0.56-0.65, version 1 frames 0.34-0.41. Accept a frame only at about 0.42 or lower and after a look by eye."""
import sys,glob,os,warnings;warnings.filterwarnings('ignore')
import numpy as np,dlib;M=os.environ['FACE_MODELS'].rstrip('/')+'/'
from PIL import Image
D=dlib.get_frontal_face_detector();SP=dlib.shape_predictor(M+'shape_predictor_68_face_landmarks.dat');R=dlib.face_recognition_model_v1(M+'dlib_face_recognition_resnet_model_v1.dat')
def emb(p,save=None):
    im=Image.open(p).convert('RGB');im.thumbnail((1000,1000));a=np.array(im);d=D(a,1)
    if not d:return None
    b=max(d,key=lambda r:r.area());s=SP(a,b);c=dlib.get_face_chip(a,s,size=420,padding=.35)
    if save is not None:save.append((os.path.basename(p),Image.fromarray(c)))
    return np.array(R.compute_face_descriptor(a,s,5))
if __name__=='__main__':
    H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../model/H_portrait.jpg');ch=[];h=emb(H,ch)
    for p in sys.argv[1:]:
        e=emb(p,ch);print(f'{p:28s}', 'no face found' if e is None else f'distance to H {np.linalg.norm(h-e):.3f}')
    s=Image.new('RGB',(425*min(4,len(ch)),425*-(-len(ch)//4)))
    for i,(n,c) in enumerate(ch):s.paste(c,(i%4*425,i//4*425))
    s.save('face_chips.jpg',quality=92)
