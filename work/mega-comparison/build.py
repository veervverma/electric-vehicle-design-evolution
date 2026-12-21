from pathlib import Path
import numpy as np,json,struct,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs/W11_MEGA_HALF_FRONT_SIMULATION_VIDEOS';WORK=Path(__file__).parent
ref=json.loads((ROOT/'outputs/W11_WINGLESS_SIMULATION_VIDEOS/SIDE_GEOMETRY.json').read_text())['car_length_m']
def read(file):
 raw=file.read_bytes();jl=struct.unpack_from('<I',raw,12)[0];d=json.loads(raw[20:20+jl]);b=raw[28+jl:];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'};ww={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
 def acc(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];t=np.dtype(dt[a['componentType']]);w=ww[a['type']];return np.ndarray((a['count'],w),dtype=t,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',t.itemsize*w),t.itemsize)).copy()
 vv=[];ff=[];off=0;selected=(set(range(43))-set(range(10,20))-set(range(29,43)))|{14}
 for mesh in d['meshes']:
  for p in mesh['primitives']:
   if p.get('material',0) not in selected and p.get('material',0)<43:continue
   v=acc(p['attributes']['POSITION']);f=acc(p['indices']).reshape(-1,3);vv.append(v);ff.append(f+off);off+=len(v)
 return np.vstack(vv),np.vstack(ff)
for model,views in [('MEGA_HALF_FRONT',['side','top']),('NO_WINGS',['top'])]:
 src=ROOT/f'outputs/W11_WING_EXTREMES/W11_{model}.glb';v,f=read(src)
 for view in views:
  case=('mega' if model=='MEGA_HALF_FRONT' else 'wingless')+'_'+view;nx=480;ny=144 if view=='side' else 192;dx=.03125 if view=='side' else .05;xmin=-5 if view=='side' else -7;shift=0 if view=='side' else 4.8
  p=np.column_stack((-v[:,1],-v[:,2] if view=='side' else v[:,0]+shift));mask=np.zeros((ny,nx),bool)
  for tri in p[f]:
   a,b,c=tri;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
   if abs(den)<1e-12:continue
   lo=np.maximum(0,np.floor((tri.min(0)-[xmin,0])/dx-.5).astype(int));hi=np.minimum([nx-1,ny-1],np.ceil((tri.max(0)-[xmin,0])/dx-.5).astype(int))
   if np.any(hi<lo):continue
   xx,zz=np.meshgrid(xmin+(np.arange(lo[0],hi[0]+1)+.5)*dx,(np.arange(lo[1],hi[1]+1)+.5)*dx);w1=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(zz-c[1]))/den;w2=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(zz-c[1]))/den
   mask[lo[1]:hi[1]+1,lo[0]:hi[0]+1]|=(w1>=-1e-7)&(w2>=-1e-7)&(w1+w2<=1+1e-7)
  g=dict(case=case,nx=nx,ny=ny,dx_m=dx,xmin_m=xmin,xmax_m=xmin+nx*dx,car_length_m=ref,car_length_cells=ref/dx,actual_model_length_m=float(np.ptp(p[:,0])),solid_indices=np.flatnonzero(mask.ravel()).tolist(),source_model=src.name,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),view=view,lateral_shift_m=shift,reference_length_note='Fixed wingless length for both models; this keeps Re and viscosity comparable within each view.',steps=19200 if view=='side' else 12000,stride=40 if view=='side' else 25)
  (WORK/f'{case}.json').write_text(json.dumps(g));(OUT/f'{case.upper()}_GEOMETRY.json').write_text(json.dumps(g));print(case,mask.sum(),flush=True)
# Reuse the already computed wingless side field: its solver/grid/reference are identical.
g=json.loads((ROOT/'outputs/W11_WINGLESS_SIMULATION_VIDEOS/SIDE_GEOMETRY.json').read_text());g.update(case='wingless_side',view='side',steps=19200,stride=40,lateral_shift_m=0);(WORK/'wingless_side.json').write_text(json.dumps(g));(OUT/'WINGLESS_SIDE_GEOMETRY.json').write_text(json.dumps(g))
r=json.loads((ROOT/'outputs/W11_WINGLESS_SIMULATION_VIDEOS/SIDE_RUN_STATS.json').read_text());r['reused_original_wingless_side']=True;(OUT/'WINGLESS_SIDE_RUN_STATS.json').write_text(json.dumps(r))
