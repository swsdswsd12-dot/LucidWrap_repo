from pathlib import Path
import sys,json,re,urllib.request,urllib.parse,concurrent.futures,datetime,time,statistics,html
sys.path.insert(0,'/private/tmp/lucidwrap_fullscan_lib')
from bs4 import BeautifulSoup
from PIL import Image,ImageOps,ImageDraw,ImageFont
R=Path(__file__).parent
(R/'posts').mkdir(exist_ok=True);(R/'reviews').mkdir(exist_ok=True)
inv=json.loads((R/'inventory_frozen.json').read_text());targets=[x for x in inv['rows'] if not x['excluded_case']]
def fetch(u):
 last=None
 for k in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Referer':'https://blog.naver.com/lucidwrap'}),timeout=30) as f:return f.read()
  except Exception as e:last=e
 raise last
def html_job(row):
 id=row['logNo'];d=R/'posts'/id;d.mkdir(exist_ok=True)
 try:
  raw=fetch(f'https://blog.naver.com/PostView.naver?blogId=lucidwrap&logNo={id}&redirect=Dlog&widgetTypeCall=true&noTrackingCode=true&directAccess=false');(d/'page.html').write_bytes(raw)
  soup=BeautifulSoup(raw,'html.parser');main=soup.select_one('.se-main-container');kind='smarteditor'
  if main is None:main=soup.select_one('#postViewArea');kind='legacy'
  if main is None:raise ValueError('게시물 본문 컨테이너 없음: '+soup.get_text(' ',strip=True)[:160])
  title=soup.select_one('.se-title-text') or soup.select_one('.pcol1.itemSubjectBoldfont')
  published=soup.select_one('.se_publishDate') or soup.select_one('.date.fil5')
  components=main.select('.se-component') if kind=='smarteditor' else [main]
  blocks=[];images=[];videos=[]
  for c in components:
   classes=' '.join(c.get('class',[]));lines=[p.get_text('',strip=False).replace('\u200b','').strip() for p in c.select('.se-text-paragraph')]
   if kind=='legacy':lines=c.get_text('\n',strip=False).splitlines()
   bis=[]
   for e in c.find_all('img'):
    u=e.get('data-lazy-src') or e.get('src')
    if not u or u.startswith('data:'):continue
    idx=len(images)+1;item={'index':idx,'url':html.unescape(u),'local':f'images/{idx:03d}.jpg','alt':e.get('alt',''),'classes':' '.join(e.get('class',[])),'status':'pending'};images.append(item);bis.append(idx)
   if 'video' in classes:videos.append({'block':len(blocks)+1,'text':c.get_text(' ',strip=True)})
   if lines or bis or 'video' in classes:blocks.append({'order':len(blocks)+1,'kind':classes,'lines':lines,'images':bis,'align':[p.get('class',[]) for p in c.select('.se-text-paragraph')],'bold_count':len(c.find_all(['b','strong']))})
  texts=[x for b in blocks for x in b['lines'] if x];chars=sum(len(x) for x in texts)
  if not texts and not images:raise ValueError('본문 텍스트와 이미지 모두 없음')
  record={**row,'title':title.get_text(' ',strip=True) if title else row['title'],'published_exact':published.get_text(' ',strip=True) if published else row['publication_date'],'retrieved_at_kst':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),'parser':kind,'blocks':blocks,'images':images,'video_components':videos,'text_chars':chars,'nonempty_lines':len(texts),'line_median':statistics.median(map(len,texts)) if texts else None,'download_status':'body_retrieved','human_review_status':'pending'}
  (d/'record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
  lines=[f'# {record["title"]}',f'URL: {row["url"]}',f'게시일: {record["published_exact"]}',f'카테고리 번호: {row["categoryNo"]}',f'본문 {chars}자 / 게시 이미지 {len(images)}개 / 동영상 구성요소 {len(videos)}개','']
  for b in blocks:
   lines.append(f'[블록 {b["order"]}; 사진 '+','.join(map(str,b['images']))+']');lines+=b['lines'];lines.append('')
  (d/'본문.txt').write_text('\n'.join(lines))
  return id,'ok',len(images)
 except Exception as e:
  (d/'error.json').write_text(json.dumps({'logNo':id,'url':row['url'],'error':str(e)},ensure_ascii=False,indent=2));return id,'failed',str(e)
results=[]
for n,x in enumerate(concurrent.futures.ThreadPoolExecutor(5).map(html_job,targets),1):
 results.append(x)
 if n%20==0 or n==len(targets):print('BODY',n,'of',len(targets),'photos',sum(y[2] for y in results if y[1]=='ok'),flush=True)
(R/'collection_body_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
jobs=[]
for id,status,_ in results:
 if status!='ok':continue
 d=R/'posts'/id;rec=json.loads((d/'record.json').read_text());(d/'images').mkdir(exist_ok=True)
 for im in rec['images']:jobs.append((id,im))
def image_job(job):
 id,im=job;p=R/'posts'/id/im['local']
 try:
  raw=fetch(im['url']);p.write_bytes(raw)
  with Image.open(p) as x:w,h=x.size
  return id,im['index'],'downloaded',w,h
 except Exception as e:return id,im['index'],'failed',str(e)
img_results=[]
for n,x in enumerate(concurrent.futures.ThreadPoolExecutor(10).map(image_job,jobs),1):
 img_results.append(x)
 if n%400==0 or n==len(jobs):print('IMAGES',n,'of',len(jobs),'failed',sum(z[2]=='failed' for z in img_results),flush=True)
by={}
for x in img_results:by[(x[0],x[1])]=x
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',14)
for row in targets:
 id=row['logNo'];d=R/'posts'/id
 if not (d/'record.json').exists():continue
 rec=json.loads((d/'record.json').read_text());ims=rec['images'];sheets=[]
 for im in ims:
  x=by[(id,im['index'])];im['status']=x[2]
  if x[2]=='downloaded':im['width'],im['height']=x[3:5]
  else:im['error']=x[3]
 for start in range(0,len(ims),36):
  chunk=ims[start:start+36];sheet=Image.new('RGB',(1440,45+((len(chunk)+5)//6)*194),'#f4f4f4');draw=ImageDraw.Draw(sheet);draw.text((10,10),f'{id}  images {start+1}-{start+len(chunk)} / {len(ims)}',fill='black',font=font)
  for j,im in enumerate(chunk):
   xx=(j%6)*240;yy=45+(j//6)*194
   if im['status']=='downloaded':
    with Image.open(d/im['local']) as raw:
     pic=ImageOps.exif_transpose(raw).convert('RGB');pic.thumbnail((232,163));sheet.paste(pic,(xx+4+(232-pic.width)//2,yy+(163-pic.height)//2))
   else:draw.text((xx+5,yy+30),'UNAVAILABLE',fill='red',font=font)
   draw.text((xx+6,yy+166),f'{im["index"]:03d}',fill='black',font=font)
  filename=f'sheet_{start//36+1:02d}.jpg';sheet.save(d/filename,quality=88);sheets.append(filename)
 rec['sheets']=sheets;rec['downloaded_images']=sum(x['status']=='downloaded' for x in ims);rec['failed_images']=len(ims)-rec['downloaded_images'];(d/'record.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2))
print('DONE',len(results),'bodies',len(img_results),'images',flush=True)
