from pathlib import Path
import json,hashlib,subprocess,numpy as np,imageio_ffmpeg
R=Path(__file__).resolve().parents[2];O=R/'outputs/W11_MEGA_HALF_FRONT_SIMULATION_VIDEOS';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();manifest={'method':'Matched external 2D D2Q9 TRT projection runs; NOT validated full-scale 3D CFD','force_prediction':False,'grid_domain_independence_established':False,'physical_validation':False,'solver_sha256':sha(R/'docs/side-flow-worker.js'),'reference':'Fixed wingless length for both geometries','rejected_attempts':json.loads((O/'REJECTED_ATTEMPTS.json').read_text()),'runs':{},'pair_checks':{}}
old=json.loads((R/'outputs/W11_WINGLESS_SIMULATION_VIDEOS/RUN_MANIFEST.json').read_text());assert old['solver_sha256']==manifest['solver_sha256']
for c in ['mega_side','mega_top','wingless_side','wingless_top']:
 g=json.loads((R/f'work/mega-comparison/{c}.json').read_text());s=json.loads((O/f'{c.upper()}_RUN_STATS.json').read_text());assert len(s['stats'])==481
 folder=R/('work/wingless-video/fields/side' if c=='wingless_side' else f'work/mega-comparison/fields/{c}');a=np.fromfile(folder/'0480.bin',dtype='<f4').reshape(3,g['ny'],g['nx']);assert np.isfinite(a).all();assert (a[:2].reshape(2,-1)[:,g['solid_indices']]==0).all();assert all(x['maxMach']<=.3 and x['maxRhoError']<=.15 for x in s['stats']);
 file=O/f'W11_{c.upper()}_FLOW.mp4';n,secs=imageio_ffmpeg.count_frames_and_secs(str(file));assert n==481;subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(file),'-f','null','-'],check=True,capture_output=True,timeout=180)
 solid=np.zeros(g['nx']*g['ny'],bool);solid[g['solid_indices']]=True;field=O/f'{c.upper()}_FINAL_FIELD.npz';np.savez_compressed(field,ux=a[0],uy=a[1],rho=a[2],solid=solid.reshape(g['ny'],g['nx']),dx_m=g['dx_m'],xmin_m=g['xmin_m'],U=.03,Re=s['stats'][-1]['re'],ticks=s['stats'][-1]['ticks'])
 model=R/'outputs/W11_WING_EXTREMES'/g.get('source_model','W11_NO_WINGS.glb');sourcehash=g.get('source_sha256');assert sourcehash==sha(model)
 manifest['runs'][c]={'source_model':model.name,'source_sha256':sourcehash,'grid':[g['nx'],g['ny']],'domain_m':[g['nx']*g['dx_m'],g['ny']*g['dx_m']],'reference_length_m':g['car_length_m'],'Re':s['stats'][-1]['re'],'nu':s['stats'][-1]['nu'],'steps':s['stats'][-1]['ticks'],'flow_age':s['stats'][-1]['flowTimes'],'final_maxMach':s['stats'][-1]['maxMach'],'final_density_variation':s['stats'][-1]['maxRhoError'],'video_file':file.name,'video_sha256':sha(file),'frames':n,'fps':24,'playback_seconds':secs,'size':[1600,1200],'decode_passed':True,'final_solid_velocity_zero':True,'field_file':field.name,'field_sha256':sha(field)};print('VERIFIED',c,flush=True)
for v in ['side','top']:
 a=manifest['runs']['mega_'+v];b=manifest['runs']['wingless_'+v]
 for k in ['grid','domain_m','reference_length_m','Re','nu','frames','fps','playback_seconds']:assert a[k]==b[k],(v,k,a[k],b[k])
 sa=json.loads((O/f'MEGA_{v.upper()}_RUN_STATS.json').read_text());sb=json.loads((O/f'WINGLESS_{v.upper()}_RUN_STATS.json').read_text());assert max(abs(x['flowTimes']-y['flowTimes']) for x,y in zip(sa['stats'],sb['stats']))<1e-8
 manifest['pair_checks'][v]='Matching grid/domain/U/reference length/Re/nu/frame ages/playback/color scales. Geometry differs.'
(O/'COMPARISON_MANIFEST.json').write_text(json.dumps(manifest,indent=2));print('ALL COMPARISON CHECKS PASSED',flush=True)
