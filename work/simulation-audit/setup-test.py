from pathlib import Path
import hashlib,json,math
R=Path(__file__).resolve().parents[2];P=R/'outputs/W11_MEGA_HALF_FRONT_SIMULATION_VIDEOS';m=json.loads((P/'COMPARISON_MANIFEST.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(R/'docs/side-flow-worker.js')==m['solver_sha256']
result={'solver_matches_recorded_hash':True,'physical_validation':False,'pairs':{}}
for view in ['side','top']:
 keys=['mega_'+view,'wingless_'+view];a,b=[m['runs'][k] for k in keys]
 for field in ['grid','domain_m','reference_length_m','Re','nu','steps','frames','fps','playback_seconds','size']:assert a[field]==b[field],(view,field)
 s,t=[json.loads((P/(k.upper()+'_RUN_STATS.json')).read_text())['stats'] for k in keys];assert len(s)==len(t)==481
 for x,y in zip(s,t):
  for field in ['ticks','U','nu','re','flowTimes','nx','ny','carLength','tauEven','tauOdd']:assert math.isclose(x[field],y[field],rel_tol=1e-12,abs_tol=1e-12),(view,field)
 for meta in [a,b]:assert sha(P/meta['field_file'])==meta['field_sha256']
 result['pairs'][view]={'setup_matches':True,'all_frame_ages_match':True,'final_field_hashes_match':True,'Re':a['Re'],'grid':a['grid'],'domain_m':a['domain_m']}
(R/'outputs/W11_SIMULATION_AUDIT/SETUP_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS recorded worker hash, matched pair setup, all frame ages and final-field hashes')
