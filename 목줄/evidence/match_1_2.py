from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,json
base=Path('/Users/melonjul/Desktop/LucidWrap');out=base/'목줄/evidence'
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',15)
for n in ['1','2']:
 src=sorted((base/n/'image').glob('*.jpeg'))
 def vector(f):
  with Image.open(f) as im:return np.asarray(ImageOps.exif_transpose(im).convert('RGB').resize((32,32)),dtype=np.float32).reshape(-1)
 matrix=np.stack([vector(f) for f in src])
 blogs=sorted((out/f'blog_images_{n}').glob('*.jpg'));matches=[]
 for f in blogs:
  v=vector(f);d=((matrix-v)**2).mean(axis=1);ii=np.argsort(d)[:3]
  matches.append(dict(blog_file=f.name,blog_index=int(f.stem),candidates=[dict(source=src[j].name,index=int(j)+1,rmse=float(np.sqrt(d[j]))) for j in ii],status='algorithmic candidate; verify visually'))
 (out/f'사진대응후보_{n}.json').write_text(json.dumps(matches,ensure_ascii=False,indent=2))
 picks={'1':[1,6,8,12,13,37,38,56],'2':[13,14,23,36,50,51,57,58]}[n]
 for part in range(0,len(picks),4):
  selected=picks[part:part+4];sheet=Image.new('RGB',(1400,len(selected)*450),'white');draw=ImageDraw.Draw(sheet)
  for row,idx in enumerate(selected):
   m=matches[idx-1];source=m['candidates'][0]
   for col,p in enumerate([out/f'blog_images_{n}'/f'{idx:03d}.jpg',base/n/'image'/source['source']]):
    with Image.open(p) as raw:
     im=ImageOps.exif_transpose(raw).convert('RGB');im.thumbnail((690,410));sheet.paste(im,(col*700+(690-im.width)//2,row*450))
   draw.text((10,row*450+418),f'Blog {n}-{idx:03d}',fill='black',font=font)
   draw.text((710,row*450+418),f"Source {n}-{source['index']:03d} {source['source'][27:]}",fill='black',font=font)
  sheet.save(out/f'paired_{n}_{part//4+1}.jpg',quality=90)
 print('CASE',n)
 for idx in picks:print(idx,matches[idx-1]['candidates'][0])
