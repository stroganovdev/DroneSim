from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np, json, hashlib
root=Path('E:/Drone_Sim'); out=root/'Textures'; out.mkdir(exist_ok=True)
report=[]; thumbs=[]
for src,name in [('T_Decor_Rough_01','Concrete'),('T_Gray_Stretcher_Old_01','Brick')]:
 bc=Image.open(root/'Textures_Not_Ready'/(src+'_BCM.PNG'))
 nd=Image.open(root/'Textures_Not_Ready'/(src+'_NDpR.PNG'))
 assert bc.mode==nd.mode=='RGBA' and bc.size==nd.size
 v=np.asarray(nd); xy=v[:,:,:2].astype(np.float64)/255*2-1
 q=np.sum(xy*xy,axis=2); z=np.sqrt(np.maximum(0,1-q))
 n=np.concatenate([xy,z[:,:,None]],axis=2); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-12)
 images={'BCM':bc.convert('RGB'),'R':nd.getchannel('A'),'N':Image.fromarray(np.rint((n*.5+.5)*255).clip(0,255).astype(np.uint8))}
 row={'source':src,'name':name,'size':bc.size,'xy_outside_unit_disk':int((q>1).sum()),'outputs':[]}
 for suffix,im in images.items():
  p=out/('T_'+name+'_'+suffix+'.png')
  assert not p.exists(),str(p)
  im.save(p); assert np.array_equal(np.asarray(Image.open(p)),np.asarray(im))
  row['outputs'].append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
  t=im.convert('RGB');t.thumbnail((384,384));thumbs.append((name+' '+suffix,t))
 assert np.array_equal(np.asarray(images['BCM']),np.asarray(bc)[:,:,:3])
 assert np.array_equal(np.asarray(images['R']),v[:,:,3])
 report.append(row)
dest=Path(__file__).parent
(dest/'surfaces_conversion.json').write_text(json.dumps(report,indent=2))
sheet=Image.new('RGB',(1152,820),'#222222');draw=ImageDraw.Draw(sheet)
for i,(label,t) in enumerate(thumbs):
 x=i%3*384;y=i//3*410;sheet.paste(t,(x,y+22));draw.text((x+8,y+4),label,fill='white')
sheet.save(dest/'surfaces_preview.jpg')
print(json.dumps(report,indent=2))
