from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import json
out=Path('/Users/melonjul/Desktop/LucidWrap/목줄/evidence');base=out.parent.parent
m=json.loads((out/'사진대응후보_2.json').read_text());font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',15)
sheet=Image.new('RGB',(1400,1800),'white');d=ImageDraw.Draw(sheet)
for row,i in enumerate([31,32,55,56]):
 c=m[i-1]['candidates'][0]
 for col,p in enumerate([out/'blog_images_2'/f'{i:03d}.jpg',base/'2/image'/c['source']]):
  with Image.open(p) as raw:
   im=ImageOps.exif_transpose(raw).convert('RGB');im.thumbnail((690,410));sheet.paste(im,(col*700+(690-im.width)//2,row*450))
 d.text((10,row*450+418),f'Blog 2-{i:03d}',font=font,fill='black');d.text((710,row*450+418),f"Source 2-{c['index']:03d}",font=font,fill='black')
sheet.save(out/'paired_2_3.jpg',quality=90)
