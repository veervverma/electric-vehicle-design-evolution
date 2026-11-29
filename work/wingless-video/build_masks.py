from pathlib import Path
import sys,json,hashlib,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_w11_2020_glbderived_cfd_v2 import glb_arrays,EXTERIOR_MATERIALS
root=Path(__file__).resolve().parents[2];source=root/'outputs/W11_WING_EXTREMES/W11_NO_WINGS.glb';v,f=glb_arrays(source,EXTERIOR_MATERIALS);nx=480;ny=144;dx=15/nx
for view in ['side','top']:
 p=np.column_stack((-v[:,1],-v[:,2] if view=='side' else v[:,0]+2.25));mask=np.zeros((ny,nx),bool)
 for tri in p[f]:
  a,b,c=tri;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-12:continue
  lo=np.maximum(0,np.floor((tri.min(0)-[-5,0])/dx-.5).astype(int));hi=np.minimum([nx-1,ny-1],np.ceil((tri.max(0)-[-5,0])/dx-.5).astype(int))
  if np.any(hi<lo):continue
  xx,zz=np.meshgrid(-5+(np.arange(lo[0],hi[0]+1)+.5)*dx,(np.arange(lo[1],hi[1]+1)+.5)*dx);w1=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(zz-c[1]))/den;w2=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(zz-c[1]))/den
  mask[lo[1]:hi[1]+1,lo[0]:hi[0]+1]|=(w1>=-1e-7)&(w2>=-1e-7)&(w1+w2<=1+1e-7)
 data={'nx':nx,'ny':ny,'dx_m':dx,'xmin_m':-5,'xmax_m':10,'car_length_m':float(np.ptp(p[:,0])),'car_length_cells':float(np.ptp(p[:,0])/dx),'solid_indices':np.flatnonzero(mask.ravel()).tolist(),'source_model':'W11_NO_WINGS.glb','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'projection':view,'geometry_note':'Direct unmodified exterior triangle projection of the wingless GLB; depth-separated features overlap. Not a true 3D internal or underfloor domain.'}
 (root/f'work/wingless-video/{view}-mask.json').write_text(json.dumps(data));(root/f'outputs/W11_WINGLESS_SIMULATION_VIDEOS/{view.upper()}_GEOMETRY.json').write_text(json.dumps(data));print(view,mask.sum(),flush=True)
