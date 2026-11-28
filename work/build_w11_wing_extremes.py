from pathlib import Path
import json,struct,copy,hashlib,sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/'references/mercedec-f1-2020/mercedec-f1-2020.glb';OUT=ROOT/'outputs/W11_WING_EXTREMES';OUT.mkdir(exist_ok=True)
raw=SRC.read_bytes();jl=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+jl]);binary=raw[28+jl:28+jl+struct.unpack_from('<I',raw,20+jl)[0]]
dtypes={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};widths={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(n):
 a=doc['accessors'][n];v=doc['bufferViews'][a['bufferView']];dt=np.dtype(dtypes[a['componentType']]);w=widths[a['type']];return np.ndarray((a['count'],w),dt,buffer=binary,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',w*dt.itemsize),dt.itemsize)).copy()
parts=[];audit=[];bounds={'front':[],'rear':[]}
for pi,p in enumerate(doc['meshes'][0]['primitives']):
 attrs={k:acc(v) for k,v in p['attributes'].items()};v=attrs['POSITION'];faces=acc(p['indices']).reshape(-1,3);cf=np.column_stack((-v[:,1],v[:,0],-v[:,2]))
 # Position-weld for component selection only; preserve UV/normal splits in exports.
 _,inv=np.unique(np.round(v,6),axis=0,return_inverse=True);edges=np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]));a=inv[edges[:,0]];b=inv[edges[:,1]];graph=coo_matrix((np.ones(len(a)),(a,b)),shape=(int(inv.max())+1,)*2);_,labs=connected_components(graph,directed=False);fl=labs[inv[faces[:,0]]];regions=np.full(len(faces),'body',dtype='<U5');name=doc['materials'][p['material']].get('name','')
 for lab in np.unique(fl):
  ids=np.flatnonzero(fl==lab);vv=cf[np.unique(faces[ids])];lo=vv.min(0);hi=vv.max(0);region='body'
  if hi[0]<-1.90 and hi[2]<.38:region='front'
  # Rear mainplane/flaps, endplates, DRS hardware and dedicated supporting pylons.
  if name not in ['Tyre','RIM_BLUR','mercedes_wheel_hub_BLUR','mercedes_wheel_hub','discs','EXT_Disc'] and ((lo[0]>2.20 and hi[2]>.70) or (pi==2 and lo[0]>2.10 and lo[2]>.45 and hi[2]>.60)):region='rear'
  regions[ids]=region
  if region!='body':bounds[region].append(vv);audit.append({'primitive':pi,'material':name,'faces':len(ids),'region':region,'cfd_min_m':lo.tolist(),'cfd_max_m':hi.tolist()})
 parts.append((p,attrs,faces,regions))
anchors={k:float(np.vstack(v)[:,0].max() if k=='front' else np.vstack(v)[:,0].min()) for k,v in bounds.items()}
report={'source':str(SRC.relative_to(ROOT)),'source_sha256':hashlib.sha256(raw).hexdigest(),'interpretation':'Double planform area by doubling longitudinal chord; span and height unchanged. Not twice all dimensions.','anchors_cfd_x_m':anchors,'component_selection':audit,'variants':{},'simulation_run':False}
def build(mode):
 d=copy.deepcopy(doc);buf=bytearray(binary);groups={k:[] for k in ['body','front','rear']};counts={k:0 for k in groups};metric={k:[] for k in ['front','rear']};bodydelta=0
 def append(arr,component,typ,target):
  while len(buf)%4:buf.append(0)
  off=len(buf);buf.extend(np.ascontiguousarray(arr).tobytes());vi=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(buf)-off,'target':target});ac={'bufferView':vi,'componentType':component,'count':len(arr),'type':typ};
  if typ=='VEC3' and component==5126:ac['min']=arr.min(0).astype(float).tolist();ac['max']=arr.max(0).astype(float).tolist()
  ai=len(d['accessors']);d['accessors'].append(ac);return ai
 for p,attrs,faces,regions in parts:
  for region in groups:
   ff=faces[regions==region]
   if not len(ff) or (mode=='NO_WINGS' and region!='body'):continue
   used,newids=np.unique(ff,return_inverse=True);newattrs={k:a[used].copy() for k,a in attrs.items()}
   if mode in ['DOUBLE_AREA','MEGA_9X_AREA','MEGA_HALF_FRONT'] and region!='body':
    chord_factor=3 if mode in ['MEGA_9X_AREA','MEGA_HALF_FRONT'] else 2;span_factor=3 if mode in ['MEGA_9X_AREA','MEGA_HALF_FRONT'] else 1
    if mode=='MEGA_HALF_FRONT' and region=='front':chord_factor/=np.sqrt(2);span_factor/=np.sqrt(2)
    pos=newattrs['POSITION'];x=-pos[:,1];pos[:,1]=-(anchors[region]+chord_factor*(x-anchors[region]));pos[:,0]*=span_factor
    if 'NORMAL' in newattrs:
     a=newattrs['NORMAL'];a[:,0]/=span_factor;a[:,1]/=chord_factor;a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-20)
   if region=='body':bodydelta=max(bodydelta,float(np.max(np.abs(newattrs['POSITION']-attrs['POSITION'][used]))))
   if region!='body':
    vv=newattrs['POSITION'];metric[region].append(np.column_stack((-vv[:,1],vv[:,0],-vv[:,2])))
   pr={k:copy.deepcopy(val) for k,val in p.items() if k not in ['attributes','indices']};pr['attributes']={}
   for name,a in newattrs.items():
    old=doc['accessors'][p['attributes'][name]];pr['attributes'][name]=append(a,old['componentType'],old['type'],34962)
   pr['indices']=append(newids.astype('<u4').reshape(-1,1),5125,'SCALAR',34963);groups[region].append(pr);counts[region]+=len(ff)
 if mode in ['MEGA_9X_AREA','MEGA_HALF_FRONT']:
  # Extended visual mounting struts bridge the forward-grown wing to the unchanged nose.
  pv=[];pf=[]
  for sign in [-1,1]:
   aa=np.array([-2.53,sign*.07,.20]);bb=np.array([-3.50,sign*.19,.18]);
   if mode=='MEGA_HALF_FRONT':bb[0]=anchors['front']+(bb[0]-anchors['front'])/np.sqrt(2);bb[1]/=np.sqrt(2)
   axis=bb-aa;axis/=np.linalg.norm(axis);u=np.cross(axis,[0,0,1]);u/=np.linalg.norm(u);w=np.cross(axis,u);off=len(pv)
   for end in [aa,bb]:
    for i in range(12):pv.append(end+.025*(np.cos(i*np.pi/6)*u+np.sin(i*np.pi/6)*w))
   for i in range(12):
    j=(i+1)%12;pf.extend([[off+i,off+j,off+12+j],[off+i,off+12+j,off+12+i]])
   for i in range(1,11):pf.extend([[off,off+i+1,off+i],[off+12,off+12+i,off+12+i+1]])
  vv=np.array(pv);vv=np.column_stack((vv[:,1],-vv[:,0],-vv[:,2])).astype('<f4');ff=np.array(pf,dtype='<u4');normals=np.zeros_like(vv)
  for face in ff:
   a,b,c=vv[face];n=np.cross(b-a,c-a)
   for i in face:normals[i]+=n
  normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-20)
  mat=len(d['materials']);d['materials'].append({'name':'Extended mega-wing mounting struts - visual only','pbrMetallicRoughness':{'baseColorFactor':[.055,.065,.075,1],'metallicFactor':.3,'roughnessFactor':.6},'doubleSided':True})
  groups['mounts']=[{'attributes':{'POSITION':append(vv,5126,'VEC3',34962),'NORMAL':append(normals,5126,'VEC3',34962)},'indices':append(ff.reshape(-1,1),5125,'SCALAR',34963),'material':mat}];counts['added_mounts']=len(ff)
  metric_note='Two visual mounting extensions added; not structurally engineered.'
 meshes=[];nodes=[{'name':'W11_'+mode,'rotation':doc['nodes'][0]['rotation'],'children':[]}]
 for region,pr in groups.items():
  if not pr:continue
  mi=len(meshes);meshes.append({'name':{'body':'W11 unchanged body tyres floor chassis','front':'Front wing assembly','rear':'Rear wing assembly','mounts':'MEGA extended front wing mounts'}[region],'primitives':pr});nodes[0]['children'].append(len(nodes));nodes.append({'name':meshes[-1]['name'],'mesh':mi})
 d['meshes']=meshes;d['nodes']=nodes;d['scenes']=[{'name':'W11 '+mode,'nodes':[0]}];d['scene']=0;d['buffers']=[{'byteLength':len(buf)}];d['asset']['extras']={'variant':mode,'no_simulation':True,'wing_chord_factor':3 if mode=='MEGA_9X_AREA' else 2 if mode=='DOUBLE_AREA' else 0 if mode=='NO_WINGS' else 1,'wing_span_factor':3 if mode=='MEGA_9X_AREA' else 0 if mode=='NO_WINGS' else 1};d.pop('animations',None)
 if mode=='MEGA_HALF_FRONT':d['asset']['extras'].update(wing_chord_factor=None,wing_span_factor=None,front_chord_factor=float(3/np.sqrt(2)),front_span_factor=float(3/np.sqrt(2)),rear_chord_factor=3,rear_span_factor=3)
 jb=json.dumps(d,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);buf+=b'\0'*((-len(buf))%4);total=12+8+len(jb)+8+len(buf);file=OUT/f'W11_{mode}.glb';file.write_bytes(struct.pack('<III',0x46546c67,2,total)+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(buf),0x004e4942)+buf)
 result={'file':file.name,'bytes':file.stat().st_size,'triangles':counts,'unchanged_body_max_vertex_difference_m':bodydelta,'wing_bounds_m':{}}
 for k,v in metric.items():
  if v:
   vv=np.vstack(v);result['wing_bounds_m'][k]={'min':vv.min(0).tolist(),'max':vv.max(0).tolist(),'span_m':float(np.ptp(vv[:,1])),'chord_envelope_m':float(np.ptp(vv[:,0]))}
 assert bodydelta==0
 return result
if '--half-front-only' in sys.argv:
 report=json.loads((OUT/'GEOMETRY_AUDIT.json').read_text());modes=['MEGA_HALF_FRONT']
elif '--mega-only' in sys.argv:
 report=json.loads((OUT/'GEOMETRY_AUDIT.json').read_text());modes=['MEGA_9X_AREA']
else:modes=['BASELINE','NO_WINGS','DOUBLE_AREA','MEGA_9X_AREA','MEGA_HALF_FRONT']
report['interpretation']='DOUBLE_AREA: 2x chord, 1x span, 1x height. MEGA_9X_AREA: 3x chord, 3x span, 1x height; 9x horizontal planform area. MEGA_HALF_FRONT: front 3/sqrt(2) chord and span, 4.5x original area; rear unchanged at 9x area. Geometry only; no simulations.'
for mode in modes:report['variants'][mode]=build(mode)
for k in ['front','rear']:
 a=report['variants']['BASELINE']['wing_bounds_m'][k];b=report['variants']['DOUBLE_AREA']['wing_bounds_m'][k];assert np.isclose(b['chord_envelope_m']/a['chord_envelope_m'],2);assert np.isclose(b['span_m'],a['span_m'])
for k in ['front','rear']:
 a=report['variants']['BASELINE']['wing_bounds_m'][k];b=report['variants']['MEGA_9X_AREA']['wing_bounds_m'][k];assert np.isclose(b['chord_envelope_m']/a['chord_envelope_m'],3);assert np.isclose(b['span_m']/a['span_m'],3)
if 'MEGA_HALF_FRONT' in report['variants']:
 for k in ['front','rear']:
  a=report['variants']['MEGA_9X_AREA']['wing_bounds_m'][k];b=report['variants']['MEGA_HALF_FRONT']['wing_bounds_m'][k];factor=1/np.sqrt(2) if k=='front' else 1;assert np.isclose(b['span_m']/a['span_m'],factor);assert np.isclose(b['chord_envelope_m']/a['chord_envelope_m'],factor)
assert report['variants']['NO_WINGS']['triangles']['front']==0 and report['variants']['NO_WINGS']['triangles']['rear']==0
(OUT/'GEOMETRY_AUDIT.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v['triangles'] for k,v in report['variants'].items()}))
