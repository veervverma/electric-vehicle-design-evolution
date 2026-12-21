from pathlib import Path
import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs/W11_MEGA_HALF_FRONT_SIMULATION_VIDEOS';case=sys.argv[1];view=case.split('_')[-1];geo=json.loads((ROOT/f'work/mega-comparison/{case}.json').read_text());run=json.loads((OUT/f'{case.upper()}_RUN_STATS.json').read_text());nx,ny=geo['nx'],geo['ny'];dx=geo['dx_m'];N=nx*ny;solid=np.zeros((ny,nx),bool);solid.ravel()[geo['solid_indices']]=True
W,H=1600,1200;PW,PH=1536,460;X0,Y1,Y2=32,128,650;fps=24;count=30000;rng=np.random.default_rng(20261128+(view=='top'));xmin,xmax=(-4.5,7.5) if view=='side' else(-6,10);zmin,zmax=(0,3.6) if view=='side' else(2.4,7.2);ix=round((xmin-geo['xmin_m'])/dx);iy=round(zmin/dx);cw=round((xmax-xmin)/dx);ch=round((zmax-zmin)/dx)
# RGB scientific display palettes. No flow components are synthesized here.
stops=np.array([[38,16,68],[122,35,124],[216,79,97],[255,178,62],[255,255,176]],float)
q=np.linspace(0,4,256);speed_palette=np.array([np.interp(q,np.arange(5),stops[:,c]) for c in range(3)]).T.astype(np.uint8)
def font(size,bold=False):
 for p in (["/System/Library/Fonts/Supplemental/Arial Bold.ttf"] if bold else [])+["/System/Library/Fonts/Supplemental/Arial.ttf","/System/Library/Fonts/Helvetica.ttc"]:
  try:return ImageFont.truetype(p,size)
  except OSError:pass
 return ImageFont.load_default(size=size)
f24=font(24,True);f18=font(18);f16=font(16);f30=font(30,True)
fluid=~solid.copy();fluid[-1,:]=False;fluid[:1,:]=False;fluid[:,:1]=False;fluid[:,-2:]=False
fluid[:-1,:-1]&=~(solid[:-1,1:]|solid[1:,:-1]|solid[1:,1:])
yy,xx=np.where(fluid);xm=geo['xmin_m']+(xx+.5)*dx;zm=(yy+.5)*dx;valid=(xm>xmin)&(xm<xmax)&(zm>max(.02,zmin))&(zm< (1.3 if view=='side' else zmax-.02));pool=np.column_stack((xx[valid],yy[valid]));weights=np.where((pool[:,1]*dx<.3)&(view=='side'),3.,1.);weights/=weights.sum()
def spawn(n):return pool[rng.choice(len(pool),n,p=weights)]+rng.uniform(.05,.85,(n,2))
pos=spawn(count);age=rng.integers(0,160,count);trail=np.zeros((PH,PW),np.float32)
def interp(arr,p):
 x=np.floor(p[:,0]).astype(int);y=np.floor(p[:,1]).astype(int);x=np.clip(x,0,nx-2);y=np.clip(y,0,ny-2);a=p[:,0]-x;b=p[:,1]-y
 return arr[y,x]*(1-a)*(1-b)+arr[y,x+1]*a*(1-b)+arr[y+1,x]*(1-a)*b+arr[y+1,x+1]*a*b
def safe(p):
 x=np.floor(p[...,0]).astype(int);y=np.floor(p[...,1]).astype(int);ok=(x>=1)&(x<nx-2)&(y>=1)&(y<ny-2);x=np.clip(x,0,nx-2);y=np.clip(y,0,ny-2);return ok&fluid[y,x]
def heat(speed,omega):
 rgb=speed_palette[np.minimum(255,(np.clip(speed/1.5,0,1)*255).astype(int))];t=np.clip(omega/12,-1,1);end=np.where((t<0)[...,None],np.array([42,91,203]),np.array([225,57,82]));vort=(np.array([239,227,224])+(end-np.array([239,227,224]))*np.abs(t)[...,None]).astype(np.uint8)
 for a in [rgb,vort]:a[solid]=[22,23,32]
 def crop(a):return Image.fromarray(a[iy:iy+ch,ix:ix+cw][::-1]).resize((PW,PH),Image.Resampling.BILINEAR)
 return crop(rgb),crop(vort)
path=OUT/f'W11_{case.upper()}_FLOW.mp4';writer=imageio_ffmpeg.write_frames(str(path),(W,H),fps=fps,codec='libx264',pix_fmt_in='rgb24',pix_fmt_out='yuv420p',macro_block_size=16,ffmpeg_log_level='error',output_params=['-preset','fast','-crf','25','-movflags','+faststart']);writer.send(None)
frames=sorted((ROOT/('work/wingless-video/fields/side' if case=='wingless_side' else f'work/mega-comparison/fields/{case}')).glob('*.bin'));fractions=np.linspace(0,1,7)[None,:,None]
for fi,file in enumerate(frames):
 ux,uy,rho=np.fromfile(file,dtype='<f4').reshape(3,ny,nx);stat=run['stats'][fi];speed=np.hypot(ux,uy)/run['U'];omega=(np.gradient(uy,axis=1)-np.gradient(ux,axis=0))*geo['car_length_cells']/run['U']
 if fi:
  vel=np.column_stack((interp(ux,pos),interp(uy,pos)));mid=pos+vel*run['stride']/2;v2=np.column_stack((interp(ux,mid),interp(uy,mid)));end=pos+v2*run['stride'];segments=pos[:,None,:]+(end-pos)[:,None,:]*fractions;ok=safe(segments).all(1)&(age<200)
  zm2=end[:,1]*dx;ok&=(zm2>max(.02,zmin))&(zm2<(1.3 if view=='side' else zmax-.02));trail*=.85
  points=segments[ok].reshape(-1,2);sx=((points[:,0]-ix)/cw*PW).astype(int);sy=(PH-1-(points[:,1]-iy)/ch*PH).astype(int);visible=(sx>=0)&(sx<PW)&(sy>=0)&(sy<PH);trail[sy[visible],sx[visible]]=.42;pos=end;age+=1;pos[~ok]=spawn((~ok).sum());age[~ok]=0
 a,b=heat(speed,omega);alpha=trail[...,None]
 a=Image.fromarray((np.asarray(a)*(1-alpha)+255*alpha).astype(np.uint8));b=Image.fromarray((np.asarray(b)*(1-alpha)+255*alpha).astype(np.uint8))
 im=Image.new('RGB',(W,H),'#100e18');d=ImageDraw.Draw(im);d.text((32,18),f"W11 {'MEGA HALF-FRONT (4.5x / 9x)' if case.startswith('mega') else 'WINGLESS MATCHED CONTROL'} | {view.upper()}",font=f30,fill='#f4eee9');d.text((32,64),'MATCHED COMPARISON  -  REDUCED-Re 2D STUDY  -  NO VALIDATED DOWNFORCE / DRAG PREDICTION',font=f18,fill='#ffcc64');d.text((32,101),'Speed / inlet speed: purple = slow, orange = inlet, yellow = faster',font=f18,fill='#d5bddc');im.paste(a,(X0,Y1));d.text((32,620),'Computed vorticity: blue / red = opposite rotation  |  nondimensional scale clipped at +/-12',font=f18,fill='#d5bddc');im.paste(b,(X0,Y2));
 line=f"Grid {nx} x {ny}   Re {stat['re']:.0f}   Step {stat['ticks']:,}   Flow age {stat['flowTimes']:.2f} reference lengths   Max Ma {stat['maxMach']:.3f}   Max density variation {100*stat['maxRhoError']:.2f}%"
 d.text((32,1126),line,font=f16,fill='#f4eee9');d.text((32,1151),'30,000 seeded visual tracers; not all originate upstream. Playback time is not full-scale physical time.',font=f16,fill='#cbbdd5');d.text((32,1175),'External projection only: no internal cooling / whole-floor flow or downforce prediction. '+('Top-view boundary is not a road.' if view=='top' else 'Projected floor passages may be blocked.'),font=f16,fill='#ffcc64');writer.send(np.asarray(im))
 if fi==len(frames)-1:im.save(OUT/f'{case.upper()}_PREVIEW.png')
 if fi%120==0:print(view,'render',fi,'/',len(frames),flush=True)
writer.close();print('VIDEO COMPLETE',path,path.stat().st_size,flush=True)
