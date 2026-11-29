"""Jinan SFY08: independent metre-scale geometry and MTR 4 resource pack."""
import json, math, pathlib, uuid, base64, zipfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
from surface_sides import mark_sheets, expanded_faces
from livery import TRAIN_LENGTH, SILVER, curve, draw_train_side, draw_cheek_base, smooth_outline
ROOT=pathlib.Path(__file__).resolve().parents[1]
A=ROOT/'assets/mtr/jiyang'; M=A/'models'; P=A/'properties'; T=A/'textures'
for p in [M,P,T,ROOT/'preview',ROOT/'dist']:p.mkdir(parents=True,exist_ok=True)
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
CAB_RISE=.36  # Photo-based game adaptation: 350 mm passenger floor -> 710 mm cab platform.
C={'silver':'#d2d6d9','white':'#efefe8','black':'#121b22','rubber':'#3b4246','steel':'#b4babc','floor':'#747d80','blue':'#2466c5','cyan':'#12bfe7','yellow':'#edb738','red':'#d63842','light':'#f0f8ef','screen':'#102a38','glass':'#365565','roof':'#969fa6','dark':'#222b35'}
im=Image.new('RGBA',(4096,2048),'#d2d6d9');d=ImageDraw.Draw(im);UV={}
for i,(k,c) in enumerate(C.items()):
 x=i*128;d.rectangle((x,0,x+127,127),fill=c);UV[k]=((x+64)/4096,64/2048)
glass_x=int(UV['glass'][0]*4096)-64
d.rectangle((glass_x,0,glass_x+127,127),fill=(65,94,109,0))
for index,(name,rgba) in enumerate([
 ('lining','#e8e9e3'),('cove','#f2f2ec'),('trim','#aeb9bb'),('skirt','#8a8e93'),
 ('socket','#25343c'),('purple','#a399d9'),('flange','#98a1a1')
],start=len(C)):
 x=index*128
 d.rectangle((x,0,x+127,127),fill=rgba)
 UV[name]=((x+64)/4096,64/2048)
# Original interior texture tiles: exposed wood laminate, vents, plates and reader face.
for index,name,color in [(23,'wood','#a28f80'),(24,'vent','#525c60'),(25,'fleet','#17436c'),(26,'warning','#eee8cd'),(27,'reader','#152a37'),(28,'priority','#f2f2ec'),(29,'cab_frosted',(190,205,207,205)),(30,'cab_clear',(70,94,105,70))]:
 x=index*128;d.rectangle((x,0,x+127,127),fill=color);UV[name]=((x+64)/4096,64/2048)
for x in range(128):
 shade=math.sin(x*.22)*4+math.sin(x*.81)*2
 for y in range(128):
  q=round(shade+math.sin(y*.025+x*.18)*2)
  im.putpixel((2944+x,y),(162+q,144+q,130+q,255))
for j in range(12):d.line((3077,5+j*10,3194,5+j*10),fill='#202a2e',width=3)
d.rectangle((3840,0,3967,127),fill=(92,137,142,64))
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
fleet_font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',34)
def fleet_art(image,number):
 dd=ImageDraw.Draw(image);dd.rectangle((3200,0,3327,127),fill='#17436c')
 dd.text((3264,65),'T0101-'+str(number),font=fleet_font,fill='#f4f7fa',anchor='mm')
fleet_art(im,1)
# Face graphics keep the physical aspect ratio; no text is mapped to sign edges.
d.rectangle((3328,0,3455,127),fill='#efe9d8')
for text,yy,color in [('请勿',23,'#b4383f'),('倚靠',44,'#b4383f'),('当心',75,'#625850'),('夹手',96,'#625850')]:
 d.text((3360,yy),text,font=font(19),fill=color,anchor='mm')
d.rectangle((3456,0,3583,127),fill='#14232a')
for r in [10,15,20]:
 d.arc((3488-r,6,3488+r,31),195,260,fill='#b7cbd0',width=1)
 d.arc((3488-r,6,3488+r,31),280,345,fill='#b7cbd0',width=1)
d.rounded_rectangle((3485,12,3492,25),2,outline='#dce9ea',width=1)
d.text((3488,36),'请刷卡',font=font(11),fill='#e6edef',anchor='mm')
d.text((3488,47),'Touch here',font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',7),fill='#a5bac2',anchor='mm')
d.rounded_rectangle((3463,55,3513,86),3,fill='#425a65',outline='#647d88',width=1)
d.line((3467,78,3508,78),fill='#76919c',width=1)
d.rounded_rectangle((3474,94,3502,116),2,fill='#d8e0e1')
for xx,yy in [(3478,98),(3490,98),(3478,108)]:
 d.rectangle((xx,yy,xx+6,yy+6),outline='#344b53',width=1);d.rectangle((xx+2,yy+2,xx+4,yy+4),fill='#344b53')
d.text((3488,123),'扫码乘车',font=font(7),fill='#d8e3e7',anchor='mm')
d.rectangle((3584,0,3711,127),fill='#f2f2ec')
d.rounded_rectangle((3585,11,3710,34),7,fill='#b9323d')
d.text((3648,22),'爱心专座',font=font(23),fill='white',anchor='mm')
for i,xx in enumerate([3593,3622,3651,3680]):
 d.rounded_rectangle((xx,37,xx+22,58),3,outline='#284e71',width=1)
 d.ellipse((xx+7,40,xx+11,44),fill='#284e71')
 d.line((xx+9,45,xx+9,50,xx+16,50,xx+16,55),fill='#284e71',width=2)
 if i==0:d.line((xx+5,47,xx+5,55),fill='#284e71',width=1)
 if i==1:d.ellipse((xx+11,45,xx+16,49),fill='#284e71')
 if i==2:d.ellipse((xx+13,43,xx+16,46),fill='#284e71')
def sideuv(s,y):return (s/TRAIN_LENGTH,(256+(3.35-y)/3.35*768)/2048)
draw_train_side(im)

def nose_width(y):
 return float(curve(y,[.16,.39,.71,1.10,1.43,1.85,2.48,2.94,3.15,3.25],
                      [1.03,1.16,1.22,1.25,1.255,1.25,1.23,1.19,1.15,1.12]))

def nose_front_depth(y):
 return curve(y,[.16,.38,.68,1.10,1.36,1.69,2.35,2.91,3.25],
                [.20,.12,.08,.13,.21,.34,.61,.85,1.00])

def nose_side_depth(y):
 return curve(y,[.16,.44,1.15,1.7,2.35,3.25],[.14,.12,.10,.09,.08,.07])

def front(x,y,h):
 edge=nose_width(y)
 wrap=min(1.01,abs(x)/edge)**6
 return (x,y,-h+float(nose_front_depth(y)+nose_side_depth(y)*wrap))

def cab_radius_height(t,y):
 return y-.20*t*np.maximum(0,y-2.85)/.40
# LCD and cab instrument artwork are original drawn textures, no photo decals.
d.rectangle((0,1100,2047,1519),fill='#dceeed');d.rectangle((0,1100,2047,1180),fill='#319da6')
d.text((35,1115),'济南地铁    济阳线  JIYANG LINE',font=font(36),fill='white')
d.text((780,1210),'济阳线',font=font(64),fill='#429caa');d.text((740,1320),'请留意开门方向',font=font(34),fill='#34515b')
for x in [130,1730]:
 d.rounded_rectangle((x,1220,x+180,1430),12,fill='#f2f6ef');d.rectangle((x+45,1260,x+135,1370),outline='#389ba5',width=8);d.line((x+90,1260,x+90,1370),fill='#389ba5',width=5)
d.rectangle((2110,1100,4095,1519),fill='#14202d')
small=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
for panel,x0,ww in [('cctv',2180,430),('status',2810,338),('speed',3440,370)]:
 art=Image.new('RGB',(ww,330),'#101e2c');q=ImageDraw.Draw(art)
 q.rounded_rectangle((1,1,ww-2,328),9,outline='#466274',width=2)


 if panel=='cctv':
  for k in range(4):
   xx=12+k%2*207;yy=51+k//2*134
   q.rectangle((xx,yy,xx+198,yy+125),fill='#65767b')
   q.polygon([(xx+44,yy+119),(xx+78,yy+35),(xx+125,yy+35),(xx+161,yy+119)],fill='#aebbb6')
   for seatx in [xx+15,xx+146]:
    for sy in [yy+56,yy+88]:q.rounded_rectangle((seatx,sy,seatx+34,sy+23),4,fill='#275f9a',outline='#c7d6d8',width=2)
   q.rectangle((xx+87,yy+12,xx+114,yy+27),fill='#d0e4df');q.text((xx+5,yy+4),str(k+1).zfill(2),font=small(12),fill='#e7f5ee')
 elif panel=='status':
  for k in range(3):
   xx=26+k*96;q.rounded_rectangle((xx,63,xx+82,125),8,fill='#263f53',outline='#adc9ce',width=2)
   for dx in [13,52]:q.rectangle((xx+dx,76,xx+dx+17,106),fill='#60c6a3')
  for k,title in enumerate(['牵引系统','制动系统','车门状态']):
   yy=155+k*49;q.ellipse((22,yy+3,34,yy+15),fill='#67d4a4');q.line((47,yy+9,144,yy+9),fill='#527b94',width=3)
   q.rounded_rectangle((175,yy+3,310,yy+16),3,fill='#294458');q.rounded_rectangle((176,yy+4,282-k*12,yy+15),3,fill='#4d9aaf')
 else:
  cx=ww/2;cy=205;rr=128
  for k in range(41):
   t=math.radians(210-k*6);ra=rr-12 if k%5==0 else rr-6
   col='#ee8b7e' if k>=35 else '#c9dee5'
   q.line((cx+ra*math.cos(t),cy-ra*math.sin(t),cx+rr*math.cos(t),cy-rr*math.sin(t)),fill=col,width=3 if k%5==0 else 1)
   if k%5==0:
    q.text((cx+(rr-29)*math.cos(t),cy-(rr-29)*math.sin(t)),str(k*2),font=small(15),fill='#bfd0d8',anchor='mm')
  t=math.radians(210);q.line((cx,cy,cx+78*math.cos(t),cy-78*math.sin(t)),fill='#66cde1',width=4);q.ellipse((cx-7,cy-7,cx+7,cy+7),fill='#d8eaf1')
  q.text((cx,143),'0',font=small(66),fill='#f2f8fa',anchor='mm');q.text((cx,190),'km/h',font=small(22),fill='#b8d4df',anchor='mm')
  q.line((22,265,ww-23,265),fill='#3a5365',width=2)
  q.ellipse((26,286,39,299),fill='#6ed7a6');q.line((52,292,105,292),fill='#5c8e87',width=3)
 im.paste(art,(x0,1140))
d.rectangle((0,1560,600,1710),fill='#182029')
d.text((20,1580),'T0101',font=font(90),fill='#e9ecee')
d.text((700,1580),'济南地铁',font=font(65),fill='#e2e5e7')
d.text((20,1750),'请勿倚靠  |  当心夹手',font=font(42),fill='#3b4348')
# Painted front mask, silver U-shaped surround, and dark integrated lower plough.
def fp(t,y):return (2122+(t+1)*.5*1958,1556+(3.25-y)/3.09*477)
def paint_outline(points, fill, project=fp, rounded=True):
 points=smooth_outline(points) if rounded else points
 d.polygon([project(*p) for p in points],fill=fill)
 return points
d.rectangle((2110,1550,4095,2047),fill=SILVER)
paint_outline([(-.88,3.18),(-.73,3.32),(0,3.36),(.73,3.32),(.88,3.18),(.93,2.90),(.91,1.83),
               (.82,1.56),(.53,1.42),(0,1.39),(-.53,1.42),(-.82,1.56),(-.91,1.83),(-.93,2.90)],'#1a2027')
paint_outline([(-.95,1.25),(-.75,1.11),(-.49,1.095),(0,1.09),(.49,1.095),(.75,1.11),(.95,1.25),
               (.91,.48),(.81,.23),(0,.148),(-.81,.23),(-.91,.48)],'#171b21')
paint_outline([(-.60,.29),(-.44,.49),(0,.54),(.44,.49),(.60,.29),(0,.215)],'#2b2f34')
glass=paint_outline([(-.80,2.89),(-.76,2.97),(.76,2.97),(.80,2.89),(.78,1.99),(.64,1.81),
                     (0,1.765),(-.64,1.81),(-.78,1.99)],(65,94,109,0))
# Recessed smoked destination bezel and fleet number, integrated into the front skin.
bx,by=fp(0,3.08)
d.rounded_rectangle((bx-454,by-13,bx+454,by+13),radius=5,fill='#151d24')
head_idle=Image.new('RGBA',(908,26),'#151d24');hd=ImageDraw.Draw(head_idle)
idle_glyph=Image.new('RGBA',(140,26));ImageDraw.Draw(idle_glyph).text((70,13),'不载客',font=font(18),fill='#ffc489',anchor='mm')
idle_glyph=idle_glyph.resize((756,26),Image.Resampling.LANCZOS);head_idle.alpha_composite(idle_glyph,(76,0))
im.paste(ImageOps.mirror(head_idle),(round(bx-454),round(by-13)))
# A dedicated high-resolution plate replaces the low-resolution, stretched front paint.
number=Image.new('RGBA',(900,180),'#171b21');nd=ImageDraw.Draw(number)
number_font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',190)
advances=[nd.textlength(ch,font=number_font) for ch in 'T0101']
cursor=(900-sum(advances)-4*25)/2
for ch,advance in zip('T0101',advances):
 nd.text((cursor+advance/2,90),ch,font=number_font,fill='#e9ecec',anchor='mm')
 cursor+=advance+25
d.rectangle((0,1828,984,2047),fill='#171b21')
im.paste(number,(32,1848))
badge_x,badge_y=fp(0,1.52)
d.rounded_rectangle((badge_x-47,badge_y-12,badge_x+47,badge_y+12),radius=6,fill='#ffffff')
# Silver tapered lamp enclosures and optics are projected on the same front skin.
LAMP_CENTRES=[(.906,.66),(.904,.80),(.918,.95)]
for sign in [-1,1]:
 outline=[(.811,.487),(.955,.480),(.980,.659),(.984,1.124),(.963,1.231),(.905,1.17),(.815,.991),(.792,.730)]
 paint_outline([(sign*x,y) for x,y in outline],'#11171e')
 paint_outline([(sign*(.906+(x-.906)*.83),.83+(y-.83)*.91) for x,y in outline],'#dae0e2')
 paint_outline([(sign*x,y) for x,y in [(.835,.607),(.944,.592),(.949,.533),(.832,.525)]],'#c6424d')
 for x,y in LAMP_CENTRES:
  px,py=fp(sign*x,y)
  for rx,ry,color in [(34,12,'#8c989f'),(28,9,'#eaf0ef'),(16,6,'#6f7f8a'),(10,4,'#ccd5d7')]:
   d.ellipse((px-rx,py-ry,px+rx,py+ry),fill=color)
 # Two amber position markers beside the destination.
 px,py=fp(sign*.63,3.08)
 d.ellipse((px-12,py-3,px+12,py+3),fill='#cd7740')
def cab_uv(t,y):return (1200+t*840,1555+(3.25-y)/3.09*481)
def cheek_position(t,y):
 s=nose_front_depth(y)+nose_side_depth(y)
 return s+(2.55-s)*t,cab_radius_height(t,y)
draw_cheek_base(im,cheek_position)
paint_outline([(.060,2.89),(.184,3.155),(.669,3.145),(.720,2.988),(.635,2.24),(.462,1.902),
               (.278,1.70),(.095,1.692)],SILVER,cab_uv)
paint_outline([(.078,2.86),(.196,3.103),(.640,3.098),(.674,2.964),(.600,2.25),(.439,1.93),
               (.282,1.75),(.116,1.742)],'#202934',cab_uv)
cab_side_window=paint_outline([(.099,2.815),(.208,3.035),(.605,3.028),(.621,2.93),(.543,2.26),
                               (.423,2.010),(.293,1.855),(.139,1.830)],(65,94,109,0),cab_uv)
def inside_front_uv(u,y):
 return (int(8+(u+1)*1014),int(132+(3.25-y)/3.05*119))
def inside_side_uv(u,y):
 return (int(2060+u*2010),int(132+(3.25-y)/3.05*119))
for region,coords,opening in [
 ((0,128,2047,255),inside_front_uv,glass),
 ((2048,128,4095,255),inside_side_uv,cab_side_window)
]:
 d.rectangle(region,fill='#dce0de')
 d.polygon([coords(*v) for v in opening],fill=(65,94,109,0))
fallback=ROOT/'preview/v8_lcd_route.png'
if fallback.exists():
 im.paste(Image.open(fallback).convert('RGBA').resize((2048,420),Image.Resampling.LANCZOS),(0,1100))
im.save(T/'atlas.png')
for number in [2,3]:
 variant=im.copy();vd=ImageDraw.Draw(variant)
 fleet_art(variant,number)
 variant.save(T/('atlas_'+str(number)+'.png'))
for name,base in [('gangway_outer',(113,123,123)),('gangway_inner',(62,70,75)),('gangway_floor',(87,95,97)),
                  ('gangway_skin',(157,164,164)),('gangway_base',(52,57,63))]:
 tex=Image.new('RGB',(64,64))
 for x in range(64):
  for y in range(64):
   shade=round((math.cos(x*math.tau/8)*.5+.5)*19)
   tex.putpixel((x,y),tuple(q-shade for q in base))
 tex.save(T/(name+'.png'))

class Mesh:
 def __init__(self):self.groups={}
 def poly(self,g,v,c='silver',uv=None):
  if uv and g in {'shell','cab_roof'}:c='paint'
  if uv is None and c in {'wood','vent'}:
   tile=int(UV[c][0]*4096)//128
   axes=[max(p[k] for p in v)-min(p[k] for p in v) for k in range(3)]
   uaxis=max((0,2),key=lambda k:axes[k]);vaxis=1 if axes[1]>1e-8 else (2 if uaxis==0 else 0)
   def coord(p,k):return .03+.94*(p[k]-min(q[k] for q in v))/max(axes[k],1e-8)
   normal=np.cross(np.subtract(v[1],v[0]),np.subtract(v[2],v[0]))
   reverse_u=(uaxis==0 and normal[2]<0) or (uaxis==2 and normal[0]>0)
   uv=[((tile*128+(1-coord(p,uaxis) if reverse_u else coord(p,uaxis))*127)/4096,(127-coord(p,vaxis)*127)/2048) for p in v]
  self.groups.setdefault(g,[]).append({'v':[list(map(float,p)) for p in v],'c':c,'uv':uv or [UV[c]]*len(v)})
 def two_sided(self,g,v,c,uv=None):
  self.poly(g,v,c,uv)
  self.poly(g,v[::-1],c,uv[::-1] if uv else None)
 def loft(self,g,profile,z0,z1,c):
  area=sum(x*yy-xx*y for (x,y),(xx,yy) in zip(profile,profile[1:]+profile[:1]))
  if area<0:profile=profile[::-1]
  ring0=[(x,y,z0) for x,y in profile]
  ring1=[(x,y,z1) for x,y in profile]
  self.poly(g,ring0[::-1],c)
  self.poly(g,ring1,c)
  for i in range(len(profile)):
   j=(i+1)%len(profile)
   self.poly(g,[ring0[i],ring0[j],ring1[j],ring1[i]],c)
 def box(self,g,x,y,z,w,h,l,c='silver'):
  inflation=None
  if g.startswith('door_') and not g.endswith('_glass'):
   # MTR rounds cuboid dimensions to whole BB pixels. Encode integer cores plus
   # a fractional inflate, and use the resulting physical shape in every preview/test.
   sizes=np.array([w,h,l])*16
   if l>.95 and h>.15:
    inflation=(sizes[2]-math.ceil(sizes[2]))/2
   else:inflation=min(sizes)/2
   cores=np.maximum(1 if inflation<0 else 0,np.floor(sizes-2*inflation+.5))
   w,h,l=(cores+2*inflation)/16
  v=[(x+a*w/2,y+b*h/2,z+k*l/2) for a,b,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
  for f in [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4)]:
   self.poly(g,[v[i] for i in f],c)
   if inflation is not None:self.groups[g][-1]['inflate']=float(inflation)
 def rod(self,g,a,b,r,c='steel',n=12):
  a=np.array(a,dtype=float);b=np.array(b,dtype=float);v=(b-a)/np.linalg.norm(b-a);u=np.cross(v,[0,0,1.])
  if np.linalg.norm(u)<.01:u=np.cross(v,[1.,0,0])
  u/=np.linalg.norm(u);w=np.cross(v,u);rings=[[p+r*(u*math.cos(i*math.tau/n)+w*math.sin(i*math.tau/n)) for i in range(n)] for p in [a,b]]
  self.poly(g,rings[0][::-1],c);self.poly(g,rings[1],c)
  for i in range(n):j=(i+1)%n;self.poly(g,[rings[0][i],rings[0][j],rings[1][j],rings[1][i]],c)
 def write(self,name):
  mark_sheets(self.groups)
  lines=['# Independent SFY08 metre geometry','mtllib jiyang.mtl'];idx=1;ni=1
  # Smooth normals on the painted outer skin only. Match position across the
  # front, cheek and roof groups as well as across their UV boundaries.
  skin={'shell','cab_roof'}
  normals={}
  def unit_normal(vs):
   n=np.cross(np.subtract(vs[1],vs[0]),np.subtract(vs[2],vs[0]));norm=np.linalg.norm(n)
   return n/norm if norm>1e-10 else None
  def key(v):return tuple(round(q,5) for q in v)
  for g in skin:
   for f in self.groups.get(g,[]):
    n=unit_normal(f['v'])
    if n is not None:
     for v in f['v']:normals.setdefault(key(v),[]).append(n)
  for g,fs in self.groups.items():
   if g.startswith('door_') or g=='cab_glass':continue
   lines+=['g '+g,'usemtl atlas']
   for f in expanded_faces(fs):
    vs=f['v'];n=unit_normal(vs)
    if n is None:continue
    lines+=['v '+' '.join(f'{q:.6f}' for q in v) for v in vs]
    lines+=['vt '+' '.join(f'{q:.7f}' for q in uv) for uv in f['uv']]
    flat_side=max(v[0] for v in vs)-min(v[0] for v in vs)<1e-7 and abs(abs(vs[0][0])-1.345)<1e-6
    for v in vs:
     seed=-n if f.get('_backSide') else n
     similar=[vnormal for vnormal in normals.get(key(v),[]) if np.dot(seed,vnormal)>.70] if g in skin and not flat_side else []
     normal=sum(similar) if similar else n
     if similar and f.get('_backSide'):normal=-normal
     normal=normal/np.linalg.norm(normal)
     lines.append('vn '+' '.join(f'{q:.7f}' for q in normal))
    for j in range(1,len(vs)-1):lines+=['f '+' '.join(f'{idx+k}/{idx+k}/{ni+k}' for k in [0,j,j+1])]
    idx+=len(vs);ni+=len(vs)
  (M/(name+'.obj')).write_text('\n'.join(lines)+'\n',encoding='utf-8')

def sidepatch(m,side,z1,z2,y1,y2,offset,c='silver',g='shell',x=1.345,textured=True):
 v=[(side*x,y1,z1),(side*x,y1,z2),(side*x,y2,z2),(side*x,y2,z1)]
 uv=[sideuv(z+offset,y) for _,y,z in v] if textured else None
 if side>0:v=v[::-1];uv=uv[::-1] if uv else None
 m.poly(g,v,c,uv)
def seat(m,x,z,direction=0,priority=False,compact=False,pedestal=False):
 ca,sa=math.cos(direction),math.sin(direction)
 def point(a,y,b):
  return (x+ca*a+sa*b,y,z-sa*a+ca*b)
 def cushion(map_point,half_w,half_h,corner,depth,pad):
  def ring(inset,level):
   w,h,r=half_w-inset,half_h-inset,max(.008,corner-inset)
   pts=[]
   for i,(xx,yy) in enumerate([(w-r,h-r),(-w+r,h-r),(-w+r,-h+r),(w-r,-h+r)]):
    for j in range(5):
     t=(i+j/4)*math.pi/2
     pts.append(map_point(xx+r*math.cos(t),yy+r*math.sin(t),level))
   return pts
  rings=[ring(.018,-depth),ring(0,-.015),ring(.012,0),ring(.052,.006),ring(.064,.014)]
  for k,(a,b) in enumerate(zip(rings,rings[1:])):
   for i in range(len(a)):
    j=(i+1)%len(a)
    m.poly('seats',[a[i],a[j],b[j],b[i]],pad if k==3 else 'lining')
  # Convex caps use opposite windings; the coloured face points towards the passenger.
  m.poly('seats',rings[0][::-1],'lining')
  m.poly('seats',rings[-1],pad)
 col='yellow' if priority else 'blue'
 seat_half=.198 if compact else .225
 cushion(lambda u,v,n:point(u,.796+v*.07+n,-v-.026),seat_half,.229,.065,.074,col)
 cushion(lambda u,v,n:point(-u,1.102+v,.173+.25*v-n),seat_half-.008,.307,.081,.055,col)
 for branch in ([] if pedestal else [-1,1]):
  m.rod('interior',point(branch*.112,.408,.092),point(branch*.144,.751,.017),.023,'steel')
 m.rod('interior',point(-.19,.742,.008),point(.19,.742,.008),.026,'socket')

def grab_loop(m,side,z):
 x=side*.67
 path=[(-.067,2.268),(.067,2.268),(.082,2.289),(.025,2.389),(0,2.406),(-.025,2.389),(-.082,2.289)]
 m.rod('interior',(x,2.64,z),(x,2.392,z),.013,'steel')
 m.rod('interior',(x,2.43,z),(x,2.49,z),.020,'steel')
 for a,b in zip(path,path[1:]+path[:1]):
  m.rod('interior',(x+a[0],a[1],z),(x+b[0],b[1],z),.012,'blue')

def window_bay(m,side,z0,z1,offset):
 """Close the wall around a rounded window, including the solid return from glass to liner."""
 def corner_ring(a,b,lo,hi,r):
  pts=[]
  for i,(z,y) in enumerate([(b-r,hi-r),(a+r,hi-r),(a+r,lo+r),(b-r,lo+r)]):
   for j in range(5):
    t=(i+j/4)*math.pi/2
    pts.append((z+r*math.cos(t),y+r*math.sin(t)))
  return pts
 def wall_ring(a,b,lo,hi,r,x):
  return [(side*x,y,z) for z,y in corner_ring(a,b,lo,hi,r)]
 def face(g,v,c,textured=False):
  v=list(dict.fromkeys(v))
  if len(v)<3:return
  n=np.cross(np.subtract(v[1],v[0]),np.subtract(v[2],v[0]))
  if np.linalg.norm(n)<1e-9:return
  if g=='shell' and n[0]*side<0:v=v[::-1]
  if g=='interior' and n[0]*side>0:v=v[::-1]
  m.poly(g,v,c,[sideuv(z+offset,y) for _,y,z in v] if textured else None)
 def band(a,b,g,c,textured=False):
  for i in range(len(a)):
   j=(i+1)%len(a)
   v=[a[i],a[j],b[j],b[i]]
   face(g,v,c,textured)
 outer=wall_ring(z0+.087,z1-.087,1.19,2.28,.092,1.345)
 gasket=wall_ring(z0+.103,z1-.103,1.206,2.264,.077,1.332)
 inner=wall_ring(z0+.071,z1-.071,1.17,2.30,.105,1.222)
 def close_rect(ring,x,low,high,g,c,textured=False):
  # Each rounded corner is a fan to the matching sharp boundary corner.
  a=[(side*x,y,z) for y,z in [(high,z1),(high,z0),(low,z0),(low,z1)] for _ in range(5)]
  band(a,ring,g,c,textured)
 close_rect(outer,1.345,.35,3.05,'shell','silver',True)
 close_rect(inner,1.222,.35,2.81,'interior','lining')
 band(outer,gasket,'shell','rubber')
 rebate=[(side*1.273,(y+yy)/2,(z+zz)/2) for (_,y,z),(_,yy,zz) in zip(gasket,inner)]
 band(gasket,rebate,'interior','rubber')
 band(rebate,inner,'interior','trim')
 m.two_sided('glazing',[(side*1.329,y,z) for _,y,z in gasket],'glass')

ART={'fleet':(3200,44,3327,86),'priority':(3584,10,3711,59),'warning':(3328,12,3392,108),'reader':(3456,0,3520,127)}
def decal(m,side,x,y,z,w,h,key,flip=False):
 # side=0 is a transverse end wall; +/-1 is an interior side wall.
 left=-w/2;right=w/2
 v=[(x+left,y-h/2,z),(x+right,y-h/2,z),(x+right,y+h/2,z),(x+left,y+h/2,z)] if side==0 else [(side*x,y-h/2,z-side*w/2),(side*x,y-h/2,z+side*w/2),(side*x,y+h/2,z+side*w/2),(side*x,y+h/2,z-side*w/2)]
 u0,v0,u1,v1=ART[key];uv=[(u0/4096,v1/2048),(u1/4096,v1/2048),(u1/4096,v0/2048),(u0/4096,v0/2048)]
 if flip:uv=[uv[1],uv[0],uv[3],uv[2]]
 m.two_sided('interior',v,key,uv)

def card_reader(m,side,z):
 def outline(w,h,r,x):
  points=[]
  for k,(zz,yy) in enumerate([(w/2-r,h/2-r),(-w/2+r,h/2-r),(-w/2+r,-h/2+r),(w/2-r,-h/2+r)]):
   for j in range(5):
    t=(k+j/4)*math.pi/2
    points.append((side*x,1.34+yy+r*math.sin(t),z+zz+r*math.cos(t)))
  return points
 rings=[outline(.20,.38,.028,1.09),outline(.20,.38,.028,1.07),outline(.184,.364,.025,1.034)]
 m.two_sided('interior',rings[0],'socket')
 for a,b in zip(rings,rings[1:]):
  for i in range(len(a)):
   j=(i+1)%len(a);m.two_sided('interior',[a[i],a[j],b[j],b[i]],'cyan')
 front=outline(.173,.352,.023,1.031)
 uv=[((3456+(1-((p[2]-z)/.173+.5) if side<0 else ((p[2]-z)/.173+.5))*64)/4096,(127-((p[1]-1.34)/.352+.5)*127)/2048) for p in front]
 m.two_sided('interior',front,'reader',uv)
 m.rod('interior',(side*1.14,1.34,z),(side*1.09,1.34,z),.032,'steel',12)

def lcd_mount(m,side,z):
 m.loft('interior',[(side*x,y) for x,y in [(1.05,2.79),(1.14,2.42),(1.26,2.38),(1.324,2.55),(1.324,2.85)]],z-1.055,z+1.055,'lining')
 def point(zz,y,offset=0):
  x=1.14-(y-2.42)*.09/.37-offset
  return (side*x,y,z+zz)
 def panel(group,width,lo,hi,color,offset,uv=None):
  v=[point(-width,lo,offset),point(width,lo,offset),point(width,hi,offset),point(-width,hi,offset)]
  if side<0:
   v=v[::-1]
   if uv:uv=[uv[2],uv[3],uv[0],uv[1]]
  m.poly(group,v,color,uv)
 panel('interior',1.010,2.42,2.78,'socket',.005)
 panel('passenger_lcd',.975,2.435,2.765,'screen',.008,
       [(0,1519/2048),(2047/4096,1519/2048),(2047/4096,1100/2048),(0,1100/2048)])

def make_car(name,L,offset,cab=False):
 m=Mesh();h=L/2;start=-h+2.55 if cab else -h+.25;end=h-.25
 doors=[-1.5,2.5] if cab else [-2.5,2.5]
 # Floor extends through native flexible gangway; cab passenger floor stops at partition.
 m.box('interior',0,.305,(start+end)/2,2.58,.09,end-start,'floor')
 m.box('interior',0,2.88,(start+end)/2,2.42,.10,end-start,'white')
 for side in [-1,1]:
  for zz in ([] if cab else [-4.85,4.85]):
   pod_length=1.80 if cab else 1.75
   m.box('interior',side*.765,.52,zz,.87,.34,pod_length,'floor')
   m.box('interior',side*.765,.694,zz,.87,.008,pod_length,'lining')
   for rib in range(10):
    m.box('interior',side*.327,.51,zz-.74+rib*.16,.006,.25,.008,'socket')
  cuts=sorted(set([start,end]+[q for z in doors for q in [z-1,z+1]]))
  for a,b in zip(cuts,cuts[1:]):
   if not start<=a<b<=end:continue
   isdoor=any(abs((a+b)/2-z)<.99 for z in doors)
   if isdoor:
    for y1,y2 in [(.16,.351),(2.338,3.05)]:sidepatch(m,side,a,b,y1,y2,offset)
    continue
   sidepatch(m,side,a,b,.16,.35,offset)
   width=b-a;n=max(1,math.ceil(width/1.8))
   for k in range(n):
    window_bay(m,side,a+k*width/n,a+(k+1)*width/n,offset)
   m.box('interior',side*1.215,.399,(a+b)/2,.045,.098,b-a,'floor')
  # Continuous opaque cove joins to the ceiling and heads of every aperture.
  m.loft('interior',[(side*x,y) for x,y in [(1.324,2.78),(1.193,2.78),(1.048,2.827),(.93,2.835),(.93,2.96),(1.33,2.96)]],start,end,'cove')
  # Rounded roof shoulders, 8 sections per side.
  for j in range(8):
   t=j/8*math.pi/2;tt=(j+1)/8*math.pi/2
   x1=side*(1.12+.225*math.cos(t));y1=3.05+.225*math.sin(t)
   x2=side*(1.12+.225*math.cos(tt));y2=3.05+.225*math.sin(tt)
   v=[(x1,y1,start),(x1,y1,end),(x2,y2,end),(x2,y2,start)]
   if side>0:v=v[::-1]
   m.poly('shell',v,'silver',[sideuv(z+offset,y) for _,y,z in v])
  for z in doors:
   # Machined thresholds, header, red emergency panels and grab poles.
   m.box('interior',side*1.233,.346,z,.207,.022,2.0,'steel')
   for groove in [-.074,-.042,-.01,.022,.054]:
    m.box('interior',side*(1.233+groove),.358,z,.006,.002,1.97,'rubber')
   m.box('shell',side*1.333,2.341,z,.042,.026,2.04,'rubber')
   lcd_mount(m,side,z)
   # Door pillar card readers with blue edges, dark display and contactless target.
   reader_z=z+math.copysign(1.13,z)
   card_reader(m,side,reader_z)
   decal(m,side,1.190,2.18,z-1.10,.12,.18,'warning')
   m.box('interior',side*1.240,2.382,z,.172,.108,2.02,'lining')
   m.two_sided('interior',[(side*1.138,2.422,z-1.0),(side*1.138,2.422,z+1.0),(side*1.152,2.326,z+1.0),(side*1.152,2.326,z-1.0)],'lining')
   m.box('interior',side*1.240,2.337,z,.172,.018,2.02,'trim')
   for dz in [-1.055,1.055]:
    m.box('shell',side*1.331,1.345,z+math.copysign(1.004,dz),.045,1.99,.040,'rubber')
    m.box('interior',side*1.263,1.35,z+dz,.12,1.99,.11,'lining')
    m.box('interior',side*1.290,1.36,z+math.copysign(1.009,dz),.078,1.98,.017,'rubber')
    for ya,yb in [(.87,1.84)]:
     a=(side*1.142,ya,z+dz);b=(side*1.142,yb,z+dz)
     m.rod('interior',a,b,.017)
     m.rod('interior',a,(side*1.205,ya-.055,z+dz),.017)
     m.rod('interior',b,(side*1.205,yb+.055,z+dz),.017)
    m.box('interior',side*1.196,1.98,z+dz,.019,.215,.074,'red')
    m.box('interior',side*1.184,1.995,z+dz,.006,.033,.030,'black')
   for leaf in [-1,1]:
    g=f'door_{"l" if side<0 else "r"}_{doors.index(z)}_{"a" if leaf<0 else "b"}'
    zz=z+leaf*.5
    # Flush double plug doors: black window band, silver bottom and visible seals.
    for y,hh,color in [(.65,.60,'silver'),(2.235,.21875,'black')]:
     m.box(g,side*1.350,y,zz,.055,hh,.984375,color)
     m.box(g,side*1.295,y,zz,.055,hh,.984375,'lining')
    # Narrow meeting stiles; the outer stile remains wider at the fixed jamb.
    for dz,ww in [(leaf*.43,.125),(-leaf*.469,.046)]:
     m.box(g,side*1.350,1.55,zz+dz,.055,1.20,ww,'black')
     m.box(g,side*1.295,1.55,zz+dz,.055,1.20,ww,'lining')
    m.box(g+'_glass',side*1.355,1.55,zz,.025,1.20,.72,'glass')
    for dz in [-.48,.48]:
     m.box(g,side*1.383,1.345,zz+dz,.009,1.99,.02,'rubber')
    m.box(g,side*1.382,.369,zz,.010,.038,.9375,'steel')
    m.box(g,side*1.386,1.52,zz-leaf*.461,.004,1.10,.026,'blue')
    for xx in [1.382,1.252]:
     m.box(g,side*xx,1.345,zz-leaf*.493,.012,1.99,.014,'rubber')
  # Longitudinal seats between doors, transverse pairs over compact bogie envelopes.
  for z in ([-.22,.26,.74,1.22] if cab else [-.72,-.24,.24,.72]):seat(m,side*.891,z,side*math.pi/2,priority=z==(1.22 if cab else .72))
  for z in ([4.80] if cab else [-4.15,4.15]):
   for xx in [.566,.982]:seat(m,side*xx,z,0 if z>0 else math.pi,compact=True,pedestal=not cab)
  # The cab partition's passenger face is start+.606; stop the rail there,
  # rather than running it through the jamb into the driver's room.
  rail_start=start+.608 if cab else start+.3
  m.rod('interior',(side*.67,2.64,rail_start),(side*.67,2.64,end-.3),.017)
  for support in np.arange(start+.48,end-.3,1.8):
   if cab and support<rail_start:support=rail_start+.12
   m.rod('interior',(side*.67,2.64,support),(side*.67,2.81,support),.019,'steel')
  for z in np.arange(start+.65,end-.3,.64):
   if all(abs(z-door)>.83 for door in doors):grab_loop(m,side,z)
  m.box('interior',side*.84,2.826,(start+end)/2,.115,.035,end-start-.08,'cove')
  decal(m,side,1.190,2.60,.65 if cab else 0,.50,.193,'priority')
  m.box('lights',side*.84,2.804,(start+end)/2,.086,.013,end-start-.11,'light')
 for z in doors:
  m.rod('interior',(0,.36,z),(0,2.81,z),.021,'steel',16)
  m.rod('interior',(0,.35,z),(0,.39,z),.052,'steel',16)
  m.rod('interior',(0,2.78,z),(0,2.82,z),.065,'steel',16)
 for zz in np.arange(start+.5,end-.25,1.4):
  m.box('interior',0,2.822,zz,1.78,.007,.011,'trim')
 for zz in [start+.6,end-.6]:
  m.rod('interior',(.35,2.81,zz),(.35,2.755,zz),.060,'white',16)
  m.rod('interior',(.35,2.755,zz),(.35,2.726,zz),.026,'black',16)
 for side in [-1,1]:
  for zz in np.arange(start+.45,end-.35,1.15):
   m.box('interior',side*.91,2.814,zz,.035,.014,.54,'vent')
 m.box('shell',0,3.2525,(start+end)/2,2.24,.045,end-start,'roof')
 # Roof packages: battery boxes, HVAC with slatted condenser faces, cable conduits.
 for z in ([0,3.65] if cab else [-3.4,3.4]):
  m.box('shell',0,3.45,z,1.78,.34,1.85,'roof')
  for xx in [-.46,.46]:
   m.rod('shell',(xx,3.625,z),(xx,3.645,z),.29,'dark',24)
  for j in range(16):m.box('shell',0,3.635,z-.82+j*.105,1.68,.025,.024,'steel')
 for xx in [-.96,.96]:m.rod('shell',(xx,3.34,start+.4),(xx,3.34,end-.4),.025,'rubber')
 # End portal and articulated bellows, no opaque blocking end cap.
 for z in ([end] if cab else [start,end]):
  direction=1 if z>0 else -1
  for side in [-1,1]:
   m.loft('interior',[(side*x,y) for x,y in [(.79,.35),(1.205,.35),(1.23,.49),(1.23,2.99),(1.19,3.10),(.79,2.71)]],z-.056,z+.056,'lining')
   m.box('interior',side*.985,1.55,z-direction*.063,.39,2.30,.004,'wood')
   m.box('interior',side*.790,1.49,z,.030,2.27,.10,'rubber')
  m.box('interior',0,2.86,z,2.49,.32,.12,'lining')
  decal(m,0,-1.02,2.56,z-direction*.066,.31,.103,'fleet',flip=direction>0)
  m.box('interior',0,2.675,z,1.59,.047,.10,'rubber')
  m.box('interior',0,.311,z+direction*.125,1.55,.079,.255,'floor')
  # End rings overlap the moving outside skin and cover its edges on curves.
  for side in [-1,1]:
   m.loft('shell',[(side*x,y) for x,y in [(1.235,.215),(1.328,.215),(1.342,.41),
                     (1.342,2.99),(1.299,3.17),(1.235,3.19)]],
          min(z,z+direction*.068),max(z,z+direction*.068),'flange')
  m.box('shell',0,3.168,z+direction*.03,2.54,.056,.078,'flange')
 if not cab:
  # Single-arm pantograph, insulated base, contact shoe and springs.
  m.box('shell',0,3.40,0,1.4,.12,1.15,'dark')
  for x in [-.48,.48]:
   m.rod('shell',(x,3.44,-.4),(x,3.65,-.4),.07,'red')
   m.rod('shell',(x,3.65,-.4),(x,4.37,.55),.035,'red')
   m.rod('shell',(x,4.37,.55),(x,4.98,-.45),.025,'steel')
  m.box('shell',0,4.98,-.45,1.70,.045,.16,'dark')
 if cab:make_cab(m,h,start,offset)
 # Recessed wheel skirts and flush panel seams.
 for side in [-1,1]:
  for z in ([-3.8] if cab else [-4.85,4.85]):
   # The low running gear is concealed by long, almost horizontal trim.
   for standoff,scale,color in [(.018,1,'black'),(.029,.875,'skirt')]:
    def skirt_pt(u,f):
     top=float(curve(u,[-1.19,-1.12,-1.00,-.87,.87,1.0,1.12,1.19],
                    [.235,.385,.564,.627,.627,.564,.385,.235]))
     y=.41+(.176+(top-.176)*f-.41)*scale
     zz=z+u*scale*(1 if cab else .75)
     skin=1.345
     if cab and zz<start:
      edge=nose_width(y)
      begin=front(edge,y,h)[2]
      t=float(np.clip((zz-begin)/(start-begin),0,1))
      skin=edge+(1.345-edge)*(1-(1-t)**3)
     return (side*(skin+standoff),y,zz)
    # Tessellate across the curved cheek so the cover stays clear of the skin.
    us=np.linspace(-1.19,1.19,33)
    for a,b in zip(us,us[1:]):
     for lo,hi in [(.0,.25),(.25,.5),(.5,.75),(.75,1.)]:
      v=[skirt_pt(a,lo),skirt_pt(b,lo),skirt_pt(b,hi),skirt_pt(a,hi)]
      m.poly('shell',v[::-1] if side>0 else v,color)
   if not cab:m.box('shell',side*1.356,.287,z,.007,.017,1.39,'trim')
  lamps=[(-2.37,.94),(1.32,.96),(3.38,.96)] if cab else [(-4.56,.96),(.02,.96),(4.49,.96)]
  for z,y in lamps:
   m.box('shell',side*1.348,y,z,.014,.044,.105,'yellow')
   m.box('shell',side*1.346,y,z+.182,.008,.037,.032,'red')
 m.write(name);return m,doors

def make_cab(m,h,start,offset):
 def cab_side(s,t,y):
  x,_,z=front(nose_width(y),y,h)
  easing=1-(1-t)**3
  return (s*(x+(1.345-x)*easing),cab_radius_height(t,y),z+(start-z)*t)
 # The front and both side cheeks share exactly the same edge points.
 roof_samples=sorted({float(i/16) for i in range(-16,17)} |
  {side*(1.12+.225*math.cos(i*math.pi/16))/1.345 for i in range(1,9) for side in [-1,1]})
 # Use the same station samples for the top edge of the nose and the roof loft.
 levels=sorted(set(np.linspace(.16,3.25,45)) | {.38,.68,1.10,1.36,1.69,2.35,2.91,3.14})
 for y,yy in zip(levels,levels[1:]):
  for t,tt in zip(roof_samples,roof_samples[1:]):
   v=[front(t*nose_width(y),y,h),front(tt*nose_width(y),y,h),front(tt*nose_width(yy),yy,h),front(t*nose_width(yy),yy,h)]
   uv=[(px/4096,py/2048) for px,py in [fp(t,y),fp(tt,y),fp(tt,yy),fp(t,yy)]]
   m.poly('shell',v[::-1],'glass',uv[::-1])
   # Inward-facing mask retains the actual windscreen opening for the driver.
   rear=[(x*.982,y,z+.028) for x,y,z in v]
   inner_uv=[(px/4096,py/2048) for px,py in [inside_front_uv(t,y),inside_front_uv(tt,y),inside_front_uv(tt,yy),inside_front_uv(t,yy)]]
   m.poly('glazing',rear,'glass',inner_uv)
  for side in [-1,1]:
   stations=sorted(set(np.linspace(0,1,17)) | {.8125})
   for t,tt in zip(stations,stations[1:]):
    v=[cab_side(side,t,y),cab_side(side,tt,y),cab_side(side,tt,yy),cab_side(side,t,yy)]
    uv=[(px/4096,py/2048) for px,py in [cab_uv(t,y),cab_uv(tt,y),cab_uv(tt,yy),cab_uv(t,yy)]]
    inner_uv=[(px/4096,py/2048) for px,py in [inside_side_uv(t,y),inside_side_uv(tt,y),inside_side_uv(tt,yy),inside_side_uv(t,yy)]]
    if t>=.8125:uv=[sideuv(z+offset,yy) for _,yy,z in v]
    if side>0:v=v[::-1];uv=uv[::-1];inner_uv=inner_uv[::-1]
    m.poly('shell',v,'glass',uv)
    rear=[(x-side*.033,y,z) for x,y,z in v]
    m.poly('glazing',rear[::-1],'glass',inner_uv[::-1])
 # The driver sees opaque rubber surrounds and the silver A pillars even when the
 # game clips glass or culls the outer body shell.
 for a,b in zip(glass,glass[1:]+glass[:1]):
  for j in range(2):
   def rim(t):
    u=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
    x,_,z=front(u*nose_width(y),y,h)
    return (x*.992,y,z+.032)
   m.rod('interior',rim(j/2),rim((j+1)/2),.016,'rubber',8)
 for side in [-1,1]:
  for a,b in zip(cab_side_window,cab_side_window[1:]+cab_side_window[:1]):
   p,q=cab_side(side,*a),cab_side(side,*b)
   m.rod('interior',(p[0]-side*.035,p[1],p[2]),(q[0]-side*.035,q[1],q[2]),.023,'rubber',8)
 def face_lamp(g,u,y,rx,ry,color):
  # Light surfaces are flush optical decals on the same curved panel. The
  # millimetre offset is only enough to separate depth from the nose mesh.
  loop=[]
  for i in reversed(range(24)):
   t=i*math.tau/24
   v=y+ry*math.sin(t);x=nose_width(v)*(u+rx*math.cos(t))
   loop.append(front(x,v,h+.004))
  m.poly(g,loop,color)
 for s in [-1,1]:
  for u,y in LAMP_CENTRES:
   face_lamp('headlights',s*u,y,.011,.020,'light')
  face_lamp('taillights',s*.892,.554,.037,.032,'red')
 # Twin-arm wiper with blade, front number decal, camera and destination recess.
 for xa,xb in zip(np.linspace(-.40,.40,17),np.linspace(-.40,.40,17)[1:]):
  v=[front(xa,.74,h+.004),front(xb,.74,h+.004),front(xb,.90,h+.004),front(xa,.90,h+.004)]
  uv=[((32.5+(.4-x)/.8*899)/4096,(2027.5 if y<.8 else 1848.5)/2048) for x,y,z in v]
  m.poly('head_number',v[::-1],'black',uv[::-1])
 for a,b in [((.20,1.40),(-.25,2.18)),((.25,1.41),(-.19,2.17)),
             ((-.19,2.17),(-.25,2.18)),((-.25,2.18),(-.34,2.21)),
             ((-.24,1.99),(-.49,2.55))]:
  aa=front(*a,h+.04);bb=front(*b,h+.04);m.rod('shell',aa,bb,.013,'black')
 # The passenger shell uses a piecewise circular shoulder. Interpolate those
 # very same segments at the join, including the flat roof edge.
 shoulder_x=[1.12+.225*math.cos(i*math.pi/16) for i in range(8,-1,-1)]
 shoulder_y=[3.05+.225*math.sin(i*math.pi/16) for i in range(8,-1,-1)]
 def upper(q,t):
  edge,_,_=cab_side(1,min(1,t),3.25)
  x=q*edge
  y=3.25*(1-t)+float(np.interp(abs(q)*1.345,shoulder_x,shoulder_y))*t
  z=front(q*nose_width(3.25),3.25,h)[2]*(1-t)+start*t
  return (x,y,z)
 for t,tt in zip(np.linspace(0,1,13),np.linspace(0,1,13)[1:]):
  for q,qq in zip(roof_samples,roof_samples[1:]):
   v=[upper(q,tt),upper(qq,tt),upper(qq,t),upper(q,t)]
   uv=[sideuv(z+offset,y) for x,y,z in v] if abs((q+qq)/2)>.83 else None
   m.poly('cab_roof',v,'roof',uv)
   m.poly('interior',[(x,y-.044,z) for x,y,z in v[::-1]],'lining')
 # Backing plate spans the entire width across the cab/first-bay roof joint.
 m.box('interior',0,2.911,start-.005,2.63,.125,.28,'lining')
 # Close the plenum above the lower passenger ceiling. The old backing plate
 # stopped at 2.9735 m, leaving a rearward view through the single-sided shell.
 # Follow the cab liner's exact shoulder samples and overlap the backing plate.
 return_profile=[(upper(q,1)[0],upper(q,1)[1]-.044) for q in roof_samples]
 return_profile += [(1.345,2.96),(-1.345,2.96)]
 m.loft('interior',return_profile,start-.012,start+.012,'lining')
 for side in [-1,1]:
  # Solid reveal runs from the partition edge into the cab and passenger wall
  # returns. Its trim remains inboard of the outer livery.
  profile=[(1.179,.35),(1.339,.35),(1.339,2.994),(1.293,3.04),(1.179,2.84)]
  m.loft('interior',[(side*x,y) for x,y in profile],start-.12,start+.134,'lining')
  m.loft('interior',[(side*x,y) for x,y in [(1.172,.353),(1.199,.353),(1.199,2.82),(1.172,2.82)]],
         start+.065,start+.133,'trim')
 # Cab floor tapers and follows the inset of the lower nose. A rectangular
 # slab here would protrude through the face like a flat bumper.
 def floor_strip(fraction,y):
  safe_x=fraction*(nose_width(y)-.048)
  z=front(safe_x,y,h)[2]+.060
  return (safe_x,y,z)
 floor_x=np.linspace(-1,1,17)
 for xa,xb in zip(floor_x,floor_x[1:]):
  a,b=floor_strip(xa,.35),floor_strip(xb,.35)
  c,d=floor_strip(xa,.273),floor_strip(xb,.273)
  m.poly('interior',[(xa*1.225,.35,start+.02),(xb*1.225,.35,start+.02),b,a],'floor')
  m.poly('shell',[c,d,(xb*1.225,.273,start),(xa*1.225,.273,start)],'dark')
  m.poly('shell',[c,a,b,d],'dark')
 m.box('shell',0,3.29,-h+1.3,.18,.12,.25,'black')
 # A continuous raised cab floor encloses the running gear. No white side boxes
 # extend into the passenger bay. Its rear edge meets the partition threshold.
 # The old partition cut through the rear of the -3.8 m running gear envelope.
 # Keep 0.075 m behind its 0.855 m rear reach and 0.10 m ahead of the doorway.
 partition_start=start+.475
 cab_y=.35+CAB_RISE
 for xa,xb in zip(floor_x,floor_x[1:]):
  a,b=floor_strip(xa,cab_y),floor_strip(xb,cab_y)
  m.poly('cab_platform',[(xa*1.225,cab_y,partition_start+.100),(xb*1.225,cab_y,partition_start+.100),b,a],'floor')
 m.box('cab_platform',0,.35+CAB_RISE/2,partition_start+.087,2.45,CAB_RISE,.026,'floor')
 # One intermediate tread gives two 180 mm rises at the central entrance.
 m.box('cab_platform',0,.35+CAB_RISE/4,partition_start+.225,.875,CAB_RISE/2,.250,'floor')
 for z in [partition_start+.12+i*.025 for i in range(10)]:
  m.box('cab_platform',0,.35+CAB_RISE/2+.001,z,.77,.002,.006,'steel')
 # Translate the driver's furniture as one assembly, preserving relative heights.
 furniture_start={g:len(m.groups.get(g,[])) for g in ['interior','seats','lcd']}
 # Driver desk, instrument LCDs, controller, buttons and partition door.
 m.box('interior',0,.745,-h+1.10,2.12,.39,.74,'dark')
 m.box('interior',0,.958,-h+1.12,2.11,.036,.76,'dark')
 m.rod('interior',(-1.0,1.015,-h+.78),(1.0,1.015,-h+.78),.016,'blue')
 for x,w,lo,hi,start_u,art_w in [(-.70,.45,1.07,1.42,2180,430),(-.16,.43,1.07,1.49,2810,338),(.40,.47,1.07,1.49,3440,370)]:
  z=-h+.93
  def screen_z(y):return z+.030-(y-lo)/(hi-lo)*.060
  rim=[(x-w/2-.018,lo-.018,screen_z(lo-.018)-.009),(x+w/2+.018,lo-.018,screen_z(lo-.018)-.009),(x+w/2+.018,hi+.018,screen_z(hi+.018)-.009),(x-w/2-.018,hi+.018,screen_z(hi+.018)-.009)]
  m.two_sided('interior',rim,'black')
  rear=[(xx,yy,zz-.035) for xx,yy,zz in rim]
  m.two_sided('interior',rear,'socket')
  for i in range(4):m.two_sided('interior',[rim[i],rim[(i+1)%4],rear[(i+1)%4],rear[i]],'black')
  v=[(x-w/2,lo,z+.030),(x+w/2,lo,z+.030),(x+w/2,hi,z-.030),(x-w/2,hi,z-.030)]
  # Back of the tilted monitor is also tilted so it cannot cover its own picture.
  m.poly('lcd',v,'screen',[(start_u/4096,1470/2048),((start_u+art_w)/4096,1470/2048),((start_u+art_w)/4096,1140/2048),(start_u/4096,1140/2048)])
  m.rod('interior',(x,.98,z),(x,lo-.02,z),.022,'socket')
 # Controls form compact functional clusters instead of one row of identical buttons.
 for column in range(3):
  for row in range(3):
   x=.80+column*.11;z=-h+1.00+row*.14
   m.box('interior',x,.986,z,.073,.018,.076,'steel')
   m.rod('interior',(x,.995,z),(x,1.010,z),.021,['red','light','yellow'][row],16)
 for x in [-.91,-.78,-.65]:
  m.rod('interior',(x,.98,-h+1.35),(x,1.005,-h+1.35),.024,'steel',16)
  m.rod('interior',(x,1.005,-h+1.35),(x,1.015,-h+1.35),.018,'red' if x<-.8 else 'blue',16)
 m.box('interior',-.43,.982,-h+1.31,.13,.021,.17,'socket')
 m.rod('interior',(-.43,.99,-h+1.31),(-.43,1.13,-h+1.28),.018,'black',16)
 m.box('interior',-.43,1.13,-h+1.28,.10,.035,.045,'black')
 seat(m,0,-h+1.85,0)
 for g,first in furniture_start.items():
  for face in m.groups[g][first:]:face['v']=[(x,y+CAB_RISE,z) for x,y,z in face['v']]
 # Bare partition: narrow central door, fixed glass on BOTH sides. No protective film.
 for x in [-.95125,.95125]:m.box('interior',x,1.60,partition_start+.087,.5405,2.50,.075,'wood')
 decal(m,0,-.90,2.60,partition_start+.132,.33,.11,'fleet')
 # Butt the jamb against the header underside at 2.65 m. Their front faces
 # share a plane: overlapping their heights causes the reported z-fighting.
 for x in [-.654,.654]:m.box('interior',x,1.50,partition_start+.088,.054,2.30,.086,'trim')
 m.box('interior',0,2.73,partition_start+.088,1.288,.16,.086,'lining')
 low=cab_y+.034; high=2.656; mid=(low+high)/2
 m.box('interior',0,cab_y+.008,partition_start+.088,1.288,.016,.086,'steel')
 m.groups.pop('cab_glass',None)
 # Fixed side panes stay in the partition plane; door has its own distinct frame.
 for side in [-1,1]:
  m.box('interior',side*.627,mid,partition_start+.100,.028,high-low+.028,.028,'trim')
  m.box('interior',side*.364,mid,partition_start+.100,.026,high-low+.028,.036,'trim')
  for y in [low,high]:m.box('interior',side*.4955,y,partition_start+.100,.291,.028,.028,'trim')
  xs=sorted([side*.378,side*.613])
  m.poly('cab_glass',[(x,y,partition_start+.100) for x,y in [(xs[0],low+.014),(xs[1],low+.014),(xs[1],high-.014),(xs[0],high-.014)]],'cab_clear')
 for x in [-.337,.337]:m.box('interior',x,mid,partition_start+.100,.028,high-low+.028,.028,'trim')
 for y in [low,high]:m.box('interior',0,y,partition_start+.100,.702,.028,.028,'trim')
 m.poly('cab_glass',[(x,y,partition_start+.100) for x,y in [(-.323,low+.014),(.323,low+.014),(.323,high-.014),(-.323,high-.014)]],'cab_clear')
 m.box('interior',.275,1.40,partition_start+.141,.024,.34,.027,'steel')



scenes={};cars={}
for name,L,offset,cab in [('mc',12,6,True),('mp',12,18,False)]:
 m,doors=make_car(name,L,offset,cab);scenes[name]=m.groups;cars[name]=(L,doors)
# Four low-floor bogies: outer modules one each, middle two. Wheels concealed by shaped skirts.
b=Mesh()
for z in [-.65,.65]:
 for s in [-1,1]:
  b.rod('bogie',(s*.64,.23,z),(s*.84,.23,z),.225,'dark',24)
  b.rod('bogie',(s*.845,.23,z),(s*.855,.23,z),.125,'steel',20)
  b.box('bogie',s*1.03,.38,0,.30,.48,1.66,'roof')
b.box('bogie',0,.22,0,1.20,.22,1.8,'dark');b.write('bogie');scenes['bogie']=b.groups
(M/'jiyang.mtl').write_text('newmtl atlas\nKd 1 1 1\nd 1\nmap_Kd mtr:jiyang/textures/atlas.png\n')
(M/'jiyang_mp.mtl').write_text('newmtl atlas\nKd 1 1 1\nd 1\nmap_Kd mtr:jiyang/textures/atlas_2.png\n')
(M/'jiyang_tail.mtl').write_text('newmtl atlas\nKd 1 1 1\nd 1\nmap_Kd mtr:jiyang/textures/atlas_3.png\n')
(M/'mp.obj').write_text((M/'mp.obj').read_text().replace('mtllib jiyang.mtl','mtllib jiyang_mp.mtl'))
(M/'mc_tail.obj').write_text((M/'mc.obj').read_text().replace('mtllib jiyang.mtl','mtllib jiyang_tail.mtl'))
dump(ROOT/'source/geometry.json',scenes)
dump(P/'origin.json',{'positionDefinitions':[{'name':'origin','positions':[{}]},{'name':'flipped','positionsFlipped':[{}]}]})

def bbmodel(name,boxes):
 els=[];groups={}
 for item in boxes:
  g,a,b,c=item[:4];inflation=item[4] if len(item)>4 else 0
  if inflation:
   a=[q+inflation for q in a];b=[q-inflation for q in b]
  uid=str(uuid.uuid4());u,v=UV[c];groups.setdefault(g,[]).append(uid)
  els.append({'name':g,'type':'cube','uuid':uid,'from':a,'to':b,'inflate':inflation,'origin':[0,0,0],'box_uv':True,'uv_offset':[int(u*4096)-48,int(v*2048)-48],'faces':{k:{'uv':[u*4096,v*2048,u*4096+1,v*2048+1],'texture':0} for k in ['north','south','east','west','up','down']}})
 dump(M/(name+'.bbmodel'),{'meta':{'format_version':'4.9','model_format':'modded_entity','box_uv':True},'name':name,'resolution':{'width':4096,'height':2048},'elements':els,'outliner':[{'name':g,'origin':[0,0,0],'uuid':str(uuid.uuid4()),'children':ids} for g,ids in groups.items()],'textures':[{'id':'0','name':'atlas.png','source':'data:image/png;base64,'+base64.b64encode((T/'atlas.png').read_bytes()).decode()}]})
 return groups
for name,(L,doors) in cars.items():
 boxes=[]
 for g,fs in scenes[name].items():
  # The window hole itself remains open in MTR. A translucent cube can obscure
  # the terrain and water even with a clear texture under some render settings.
  if not g.startswith('door_') or g.endswith('_glass'):continue
  # each generated box is six consecutive faces
  for i in range(0,len(fs),6):
   vs=[v for f in fs[i:i+6] for v in f['v']];a=[min(v[k] for v in vs) for k in range(3)];b1=[max(v[k] for v in vs) for k in range(3)]
   boxes.append((g,[-b1[0]*16,a[1]*16,-b1[2]*16],[-a[0]*16,b1[1]*16,-a[2]*16],fs[i]['c'],fs[i].get('inflate',0)))
 groups=bbmodel(name+'_doors',boxes)
 floorstart=-L/2+.50 if name=='mc' else -L/2
 boxes=[('floor',[-19.7,0,-L*8],[19.7,0,-floorstart*16],'floor')]
 for s in [-1,1]:
  for i,z in enumerate(doors):
   xx=sorted([s*20.0,s*27.5]);boxes.append((f'way_{s}_{i}',[xx[0],0,-z*16-16],[xx[1],0,-z*16+16],'floor'))
 if name=='mc':
  boxes += [('floor_cab',[-19.5,CAB_RISE*16,2.875*16],[19.5,CAB_RISE*16,5.5*16],'floor'),('floor_cab_step',[-7,CAB_RISE*8,2.625*16],[7,CAB_RISE*8,2.875*16],'floor')]
 bbmodel(name+'_interaction',boxes)
 for rev in [False,True]:
  suffix='_reverse' if rev else '';pos='flipped' if rev else 'origin'
  # Leading OBJ is flipped relative to native BB coordinates; middle is symmetric.
  objpos='origin' if rev else 'flipped'
  parts=[]
  for g in scenes[name]:
   if g.startswith('door_') or g=='cab_glass':continue
   stage='INTERIOR_TRANSLUCENT' if g in ['glazing','cab_glass'] else 'LIGHT' if g in ['lights','lcd'] else 'INTERIOR' if g in ['interior','seats','cab_privacy','cab_platform'] else 'EXTERIOR'
   p={'names':[g],'positionDefinitions':[objpos],'renderStage':stage}
   if g in ['headlights','taillights']:
    p.update(renderStage='ALWAYS_ON_LIGHT',condition=('ON_ROUTE_BACKWARDS' if rev else 'ON_ROUTE_FORWARDS') if g=='headlights' else ('ON_ROUTE_FORWARDS' if rev else 'ON_ROUTE_BACKWARDS'))
   parts.append(p)
  props={'parts':parts,'modelYOffset':0,'gangwayWidth':1.558,'gangwayHeight':2.339,'gangwayYOffset':.35,'gangwayZOffset':.275,
         'barrierWidth':2.583,'barrierHeight':2.96,'barrierYOffset':.216,'barrierZOffset':.265}
  for s in ['Inner','Outer']:
   for f in ['Side','Top','Bottom']:
    material='floor' if f=='Bottom' else s.lower()
    props[f'gangway{s}{f}Resource']=f'mtr:jiyang/textures/gangway_{material}.png'
    material='base' if f=='Bottom' else 'skin'
    props[f'barrier{s}{f}Resource']=f'mtr:jiyang/textures/gangway_{material}.png'
  dump(P/(name+suffix+'.json'),props)
  # Match OBJ flip: leading cab doors use flipped native positions.
  doorpos='origin' if rev else 'flipped'
  dump(P/(name+'_doors'+suffix+'.json'),{'parts':[{'names':[g],'positionDefinitions':[doorpos],'renderStage':'INTERIOR_TRANSLUCENT' if g.endswith('_glass') else 'INTERIOR','doorAnimationType':'STANDARD','doorZMultiplier':16 if g.split('_')[3]=='a' else -16} for g in groups],'modelYOffset':0})
  dump(P/(name+'_interaction'+suffix+'.json'),{'parts':[{'names':(['floor','floor_cab','floor_cab_step'] if name=='mc' else ['floor']),'positionDefinitions':[doorpos],'type':'FLOOR'}]+[{'names':[f'way_{s}_{i}'],'positionDefinitions':[doorpos],'type':'DOORWAY'} for s in [-1,1] for i in range(2)],'modelYOffset':.35})
dump(P/'bogie.json',{'parts':[{'names':['bogie'],'positionDefinitions':['origin'],'renderStage':'EXTERIOR'}],'modelYOffset':0})
def model(name,props=None,bb=False):return {'modelResource':f'mtr:jiyang/models/{name+"_tail" if name=="mc" and props and props.endswith("_reverse") else name}.{"bbmodel" if bb else "obj"}','modelPropertiesResource':f'mtr:jiyang/properties/{props or name}.json','positionDefinitionsResource':'mtr:jiyang/properties/origin.json','textureResource':('mtr:jiyang/textures/atlas_2.png' if name=='mp' else 'mtr:jiyang/textures/atlas_3.png' if name=='mc' and props and props.endswith('_reverse') else 'mtr:jiyang/textures/atlas.png'),'flipTextureV':False}
vehicles=[]
for id,label,name,rev in [('mc1','Mc1 头车','mc',False),('mp','Mp 中间受电弓车','mp',False),('tmc2','TMc2 尾车','mc',True)]:
 L,doors=cars[name];suffix='_reverse' if rev else ''
 v={'id':'jiyang_sfy08_'+id,'name':'济南济阳线 SFY08 | '+label,'color':'14BCE1','transportMode':'TRAIN','width':2.69,'length':L,'couplingPadding1':0,'couplingPadding2':0,'hasGangway1':name=='mp' or rev,'hasGangway2':name=='mp' or not rev,'bogie1Position':(-3.8 if not rev else 3.8) if name=='mc' else -3.35,'bogie2Position':(-3.8 if not rev else 3.8) if name=='mc' else 3.35,'models':[model(name,name+suffix),model(name+'_doors',name+'_doors'+suffix,True),model(name+'_interaction',name+'_interaction'+suffix,True)],'bogie1Models':[model('bogie')],'bogie2Models':[model('bogie')] if name=='mp' else [],'tags':['family:jiyang_sfy08','iso_3166:CN','doors:2','floor:350mm'],'legacySpeedSoundBaseResource':'sp1900','legacySpeedSoundCount':120,'legacyDoorSoundBaseResource':'sp1900','legacyDoorCloseSoundTime':.5}
 vehicles.append(v)
 v.update(hasBarrier1=v['hasGangway1'],hasBarrier2=v['hasGangway2'])
 if name=='mp':v.update(bogie1Position=-4.85,bogie2Position=4.85)
 # Body attitude needs two distinct rail samples even on a single-bogie cab.
 # The virtual point carries no running-gear model. 4.75 m keeps the cab's end
 # aligned with the middle module's 4.85 m support chord on R68 and transition curves.
 if name=='mc' and not rev:v.update(bogie1Position=-3.8,bogie2Position=4.75)
 if name=='mc' and rev:
  v.update(bogie1Position=-4.75,bogie2Position=3.8,bogie1Models=[],bogie2Models=[model('bogie')])
for v in vehicles:v['scriptId']='jiyang_sfy08_lcd'
registration={
 'id':'jiyang_sfy08_lcd','scriptLocations':['mtr:jiyang/scripts/lcd.js'],'dataFetchMode':'ALL',
 'input':{'cabGlassById':{v['id']:[f['v'] for f in scenes['mc']['cab_glass']] for v in vehicles if not v['id'].endswith('_mp')},'headFacesById':{v['id']:[front(x,y,6.026) for x,y in [( .51,3.17),(.51,3.01),(-.51,3.01),(-.51,3.17)]] for v in vehicles if not v['id'].endswith('_mp')},'doorsById':{v['id']:cars['mp' if v['id'].endswith('_mp') else 'mc'][1] for v in vehicles},
          'display':{'halfWidth':.975,'bottom':2.435,'top':2.765,'xAtBase':1.14,'baseY':2.42,'slope':.09/.37,'inset':.012},
          'flipIds':[v['id'] for v in vehicles if not v['id'].endswith('_tmc2')]}
}
dump(ROOT/'assets/mtr/mtr_custom_resources.json',{'vehicles':vehicles,'vehicleScripts':[registration],'signs':[],'rails':[],'objects':[],'lifts':[]})
dump(ROOT/'pack.mcmeta',{'pack':{'pack_format':22,'description':'济南济阳线 SFY08 · 100%低地板有轨电车 · v13 | MTR 4.0.5'}})
icon=Image.new('RGB',(128,128),'#152e41');dd=ImageDraw.Draw(icon);dd.rounded_rectangle((30,10,98,112),18,fill='#d2d6d9');dd.rounded_rectangle((38,17,90,77),10,fill='#192934');dd.line((33,84,95,84),fill='#15c7e8',width=5);dd.text((35,48),'济阳',font=font(25),fill='white');icon.save(ROOT/'pack.png')
print('Built independent SFY08:',[(k,len(v)) for k,v in scenes.items()])
