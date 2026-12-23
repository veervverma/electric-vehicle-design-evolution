from pathlib import Path
import json,hashlib,subprocess,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];O=R/'outputs/W11_SIMULATION_AUDIT';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();report={'scope':'All six saved MP4s plus live-page code/UI audit','physical_validation':False,'videos':[]};ff=imageio_ffmpeg.get_ffmpeg_exe()
old=R/'outputs/W11_WINGLESS_SIMULATION_VIDEOS';new=R/'outputs/W11_MEGA_HALF_FRONT_SIMULATION_VIDEOS';om=json.loads((old/'RUN_MANIFEST.json').read_text());nm=json.loads((new/'COMPARISON_MANIFEST.json').read_text());cases=[]
for v in ['side','top']:cases.append((old,f'W11_NO_WINGS_{v.upper()}_FLOW.mp4',v.upper(),R/f'work/wingless-video/fields/{v}',om['runs'][v]))
for c in ['mega_side','mega_top','wingless_side','wingless_top']:cases.append((new,f'W11_{c.upper()}_FLOW.mp4',c.upper(),R/('work/wingless-video/fields/side' if c=='wingless_side' else f'work/mega-comparison/fields/{c}'),nm['runs'][c]))
seen={}
for idx,(folder,file,key,fields,meta) in enumerate(cases):
 p=folder/file;g=json.loads((folder/f'{key}_GEOMETRY.json').read_text());s=json.loads((folder/f'{key}_RUN_STATS.json').read_text());assert sha(p)==meta['video_sha256'];source=R/'outputs/W11_WING_EXTREMES'/g['source_model'];assert sha(source)==g['source_sha256'];mask=np.zeros(g['nx']*g['ny'],bool);mask[g['solid_indices']]=1
 n,sec=imageio_ffmpeg.count_frames_and_secs(str(p));assert n==481;subprocess.run([ff,'-v','error','-i',str(p),'-f','null','-'],check=True,capture_output=True)
 if str(fields) not in seen:
  for i,st in enumerate(s['stats']):
   a=np.fromfile(fields/f'{i:04d}.bin',dtype='<f4').reshape(3,-1);assert np.isfinite(a).all();assert (a[:2,mask]==0).all();assert abs(float(np.hypot(a[0],a[1]).max())*3**.5-st['maxMach'])<1e-6;assert abs(float(np.max(abs(a[2,~mask]-1)))-st['maxRhoError'])<1e-6
  seen[str(fields)]=len(s['stats'])
 assert all(t['maxMach']<=.3 and t['maxRhoError']<=.15 for t in s['stats']);sheet=Image.new('RGB',(1000,820),'#15121e');d=ImageDraw.Draw(sheet)
 for j,t in enumerate([0,5,10,19.9]):
  b=subprocess.check_output([ff,'-v','error','-ss',str(t),'-i',str(p),'-frames:v','1','-f','image2pipe','-vcodec','png','-']);import io;im=Image.open(io.BytesIO(b)).convert('RGB').resize((480,360));x=10+(j%2)*500;y=40+(j//2)*390;sheet.paste(im,(x,y));d.text((x,y+363),f'playback {t}s',fill='white')
 d.text((10,10),file,fill='white');sheet.save(O/f'CONTACT_{idx+1}.png');report['videos'].append({'file':str(p.relative_to(R)),'frames':n,'seconds':sec,'source_hash_matches':True,'video_hash_matches':True,'complete_decode':True,'all_recorded_fields_checked':True,'solid_velocities_zero':True,'finite_fields':True,'maxMach_peak':max(t['maxMach'] for t in s['stats']),'max_density_variation_peak':max(t['maxRhoError'] for t in s['stats'])});print('PASS',file,flush=True)
report['unique_field_snapshots_checked']=sum(seen.values());(O/'VIDEO_AUDIT.json').write_text(json.dumps(report,indent=2));print('VIDEO AUDIT COMPLETE',flush=True)
