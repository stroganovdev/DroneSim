"""Deterministic PBR unpack/downsample using an imagegen-authored variation mask.
Usage: python ConvertSurfaceLayerVariants.py --mask <png> --report-dir <dir>
Original maps are read-only. Existing outputs are never replaced.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import argparse, json, hashlib

p=argparse.ArgumentParser()
p.add_argument('--mask',type=Path,required=True)
p.add_argument('--report-dir',type=Path,required=True)
a=p.parse_args()
src=Path('E:/Drone_Sim/Textures_Not_Ready'); out=Path('E:/Drone_Sim/Textures')
names=['Dirt','Grass','Leak','Rock','Stain']; size=(2048,2048)
for name in names:
 for s in ['BCM','R','N']:
  assert not (out/f'T_{name}_{s}.png').exists(),f'Output exists: {name} {s}'
def resizef(x):
 return np.asarray(Image.fromarray(x.astype(np.float32)).resize(size,Image.Resampling.LANCZOS)).copy()
def srgb_decode(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb_encode(x):
 x=np.clip(x,0,1)
 return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def byte(x):return np.rint(np.clip(x,0,1)*255).astype(np.uint8)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

# Mirror the authored mask to ensure periodic modulation; different wrapped offsets per material.
im=Image.open(a.mask).convert('L').resize((1024,1024),Image.Resampling.LANCZOS)
m=np.asarray(im,dtype=np.float32)/255
macro=np.concatenate([np.concatenate([m,m[:,::-1]],1),np.concatenate([m[::-1],m[::-1,::-1]],1)],0)
macro=(macro-macro.mean())/max(float(macro.std()),.001)
macro=np.clip(macro,-2.5,2.5)/2.5
gains={'Dirt':(1.15,1.04,.88),'Grass':(.93,1.13,.83),'Leak':(1.06,.94,.79),'Rock':(.87,.96,1.08),'Stain':(1.10,.97,.82)}
rough_bias={'Dirt':.025,'Grass':.035,'Leak':-.035,'Rock':.02,'Stain':-.02}
report=[]; previews=[]
for i,name in enumerate(names):
 bcpath=src/f'T_{name}_{"BCA" if name in ["Leak","Stain"] else "BC"}.PNG'
 ndpath=src/f'T_{name}_NDpR.PNG'
 bc=Image.open(bcpath); nd=Image.open(ndpath)
 assert bc.size==nd.size==(4096,4096) and bc.mode==nd.mode=='RGBA'
 b=np.asarray(bc); v=np.asarray(nd)
 rgb=np.stack([resizef(srgb_decode(b[:,:,c].astype(np.float32)/255)) for c in range(3)],2)
 original=byte(srgb_encode(rgb))
 var=np.roll(macro,(i*271,i*419),(0,1))
 gain=np.array(gains[name],dtype=np.float32)
 color=rgb*gain[None,None,:]*(1+.20*var[:,:,None])
 if name=='Grass':
  # Mild dry olive patches, no displaced blades or invented relief.
  dry=np.maximum(var,0)[:,:,None]
  color=color*(1+dry*np.array([.20,-.05,-.12],np.float32))
 color=byte(srgb_encode(color))
 if name in ['Leak','Stain']:
  alpha=np.clip(resizef(b[:,:,3].astype(np.float32)/255),0,1)
  alpha=byte(alpha**(1.12 if name=='Leak' else 1.18))
  color=np.dstack([color,alpha])
 rough=byte(resizef(v[:,:,3].astype(np.float32)/255)+rough_bias[name]+.045*var)
 xy=v[:,:,:2].astype(np.float32)/255*2-1
 q=np.sum(xy*xy,axis=2)
 z=np.sqrt(np.maximum(0,1-q))
 denom=np.sqrt(np.maximum(q+z*z,1e-12))
 xyz=np.stack([resizef(xy[:,:,0]/denom),resizef(xy[:,:,1]/denom),resizef(z/denom)],2)
 xyz/=np.maximum(np.linalg.norm(xyz,axis=2,keepdims=True),1e-8)
 normal=byte(xyz*.5+.5)
 decoded=normal.astype(np.float32)/255*2-1
 assert float(np.max(np.abs(np.linalg.norm(decoded,axis=2)-1)))<.008
 outputs=[]
 for suffix,data in [('BCM',color),('R',rough),('N',normal)]:
  path=out/f'T_{name}_{suffix}.png';Image.fromarray(data).save(path)
  check=Image.open(path);assert check.size==size and np.array_equal(np.asarray(check),data)
  outputs.append({'path':str(path),'sha256':sha(path),'mode':check.mode,'size':list(check.size)})
 report.append({'name':name,'sources':[{'path':str(x),'sha256':sha(x)} for x in [bcpath,ndpath]],'outputs':outputs,'source_xy_outside_unit_disk':int((q>1).sum()),'color_change_mean_absolute_8bit':float(np.abs(color[:,:,:3].astype(float)-original).mean()),'opacity_preserved':name in ['Leak','Stain'],'changes':{'linear_rgb_gain':gains[name],'macro_color_amount':.20,'roughness_bias':rough_bias[name],'macro_roughness_amount':.045},'normal_method':'Decode 4K DirectX RG -> positive Z; vector filter to 2K; renormalize; green unchanged.'})
 previews.append((name,[Image.fromarray(original),Image.fromarray(color).convert('RGB'),Image.fromarray(rough).convert('RGB'),Image.fromarray(normal)]))
 print(name,'converted',flush=True)
a.report_dir.mkdir(parents=True,exist_ok=True)
(a.report_dir/'Conversion.json').write_text(json.dumps({'mask':{'path':str(a.mask),'sha256':sha(a.mask)},'materials':report},indent=2))
sheet=Image.new('RGB',(1280,5*350),'#202020');d=ImageDraw.Draw(sheet)
for row,(name,ims) in enumerate(previews):
 for col,(label,im) in enumerate(zip(['original 2K','variant color','roughness','normal'],ims)):
  im.thumbnail((320,320));sheet.paste(im,(col*320,row*350+26));d.text((col*320+5,row*350+5),name+' '+label,fill='white')
sheet.save(a.report_dir/'Comparison.jpg')
