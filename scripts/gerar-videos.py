import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
sans='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
scenes=[
('Marajó em pauta','Quase metade dos focos do Marajó apareceu em Portel.','Outubro e novembro de 2026'),
('1.962 de 4.133','Portel concentrou 47,5% das detecções nos 17 municípios.','BDQueimadas / INPE · Aqua/MODIS'),
('De outubro a novembro','Gurupá: de 50 para 372 focos. Chaves: de 137 para 305.','Detecções do mesmo satélite de referência'),
('Foco não é incêndio','O satélite detecta sinais de fogo. Isso não mede área queimada nem identifica quem iniciou o fogo.','Leia os boletins do Observatório do Marajó')]
def wrap(draw,s,font,maxw):
 out=['']
 for w in s.split():
  t=(out[-1]+' '+w).strip()
  if out[-1] and draw.textlength(t,font=font)>maxw:out.append(w)
  else:out[-1]=t
 return out
def content(fmt,w,h,hold):
 files=[]
 for n,(heading,body,foot) in enumerate(scenes):
  im=Image.new('RGB',(w,h),'#36543b' if n%2==0 else '#8d402f')
  d=ImageDraw.Draw(im); pad=int(w*.10); fg='#fff3dd'
  small=ImageFont.truetype(sans,int(w*.027)); big=ImageFont.truetype(serif,int(min(w,h)*.105)); med=ImageFont.truetype(sans,int(min(w,h)*.050))
  d.text((pad,int(h*.115)),'RECICLA  /  CODESINFO BELÉM',font=small,fill=fg)
  d.rectangle((pad,int(h*.185),pad+100,int(h*.192)),fill='#f1ac61')
  y=int(h*.27)
  for t in wrap(d,heading,big,w-2*pad):
   d.text((pad,y),t,font=big,fill=fg);y+=int(big.size*1.16)
  y+=int(h*.04)
  for t in wrap(d,body,med,w-2*pad):
   d.text((pad,y),t,font=med,fill=fg);y+=int(med.size*1.34)
  for j,t in enumerate(wrap(d,foot,small,w-2*pad)):d.text((pad,int(h*.82)+j*small.size*1.25),t,font=small,fill=fg)
  d.text((pad,int(h*.92)),'VÍDEO PARA REVISÃO · SEM LOCUÇÃO',font=small,fill=fg)
  assert y < h*.8
  f=Path('clips')/f'{fmt}-{n}.png';im.save(f);files.append(f)
 concat=Path('clips')/f'{fmt}.txt'
 concat.write_text(''.join(f"file '{f.name}'\nduration {hold}\n" for f in files)+f"file '{files[-1].name}'\n")
 out=Path('build')/('resumo-'+fmt+'.mp4')
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','fast','-crf','19','-movflags','+faststart','-t',str(hold*len(files)),str(out)],check=True)
 return out
print(content('instagram',720,1280,6));print(content('youtube',1280,720,8))
