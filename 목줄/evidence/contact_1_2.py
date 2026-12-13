from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import json
base=Path('/Users/melonjul/Desktop/LucidWrap')
out=base/'목줄/evidence'
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',11)
for n in ['1','2']:
 files=sorted(f for f in (base/n/'image').iterdir() if f.suffix.lower() in ['.jpeg','.jpg','.png'])
 records=[]
 for i,f in enumerate(files):
  with Image.open(f) as im:
   records.append(dict(index=i+1,filename=f.name,source_path=str(f),width=im.width,height=im.height,sheet=f'case_{n}_sheet_{i//36+1:02d}.jpg',review='contact sheet visual review'))
 (out/f'사진목록_{n}.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
 for start in range(0,len(files),36):
  chunk=files[start:start+36]
  sheet=Image.new('RGB',(1500,((len(chunk)+5)//6)*195),'white')
  draw=ImageDraw.Draw(sheet)
  for offset,f in enumerate(chunk):
   x=(offset%6)*250;y=(offset//6)*195
   with Image.open(f) as raw:
    im=ImageOps.exif_transpose(raw).convert('RGB')
    im.thumbnail((240,165))
    sheet.paste(im,(x+5+(240-im.width)//2,y+3+(165-im.height)//2))
   label=f'{n}-{start+offset+1:03d} '+f.name.replace('KakaoTalk_Image_2026-12-01-','')
   draw.text((x+5,y+172),label,fill='black',font=font)
  sheet.save(out/f'case_{n}_sheet_{start//36+1:02d}.jpg',quality=90)
 print(n,len(files),'images processed')
