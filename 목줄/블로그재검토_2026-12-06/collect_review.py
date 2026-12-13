# -*- coding: utf-8 -*-
from pathlib import Path
import json,urllib.request,urllib.parse,html,re,datetime,concurrent.futures,shutil,hashlib,statistics
import sys
sys.path.insert(0,'/private/tmp/lucid_rereview_lib')
from bs4 import BeautifulSoup
from PIL import Image,ImageOps,ImageDraw,ImageFont
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';P=BASE/'목줄_test';OLD=B/'전수분석_2026-12-04';R=B/'블로그재검토_2026-12-06';BACK=BASE/'백업/2026-12-06_블로그재검토전'
if not R.exists():
 assert not R.exists() and not BACK.exists()
 for d in ['lists','posts','reviews','검증','개정가이드','5','6']:(R/d).mkdir(parents=True,exist_ok=True)
 BACK.mkdir()
 for root in [B,P]:
  dest=BACK/root.name;dest.mkdir()
  for f in root.iterdir():
   if f.is_file() and f.suffix in ['.md','.txt']:shutil.copy2(f,dest/f.name)
  shutil.copytree(root/'전문성_작성예시',dest/'전문성_작성예시')
 shutil.copytree(P/'검토',BACK/P.name/'검토');shutil.copy2(BASE/'목줄_test.zip',BACK/'목줄_test_수정전.zip')
else:
 assert BACK.is_dir() and (BACK/'목줄_test_수정전.zip').is_file()
def fetch(u):
 last=None
 for _ in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Referer':'https://blog.naver.com/lucidwrap'}),timeout=25) as f:return f.read()
  except Exception as e:last=e
 raise last
pro=fetch('https://blog.naver.com/prologue/PrologueList.naver?blogId=lucidwrap');(R/'lists/prologue.html').write_bytes(pro)
category_ids=sorted(set(re.findall(r'categoryNo[=:]["\']?(\d+)',pro.decode('utf-8')))-{'0'},key=int)
oldcats=json.loads((OLD/'categories.json').read_text());names={str(x['categoryNo']):x['categoryName'] for x in oldcats}
category_ids=sorted(set(category_ids)|set(names),key=int)
def getlist(cat):
 rows={};pages=[];end='';raw_count=0
 for pg in range(1,150):
  u=f'https://blog.naver.com/PostTitleListAsync.naver?blogId=lucidwrap&viewdate=&currentPage={pg}&categoryNo={cat}&parentCategoryNo={cat}&countPerPage=30'
  raw=fetch(u);(R/'lists'/f'category_{cat}_{pg:03}.json').write_bytes(raw);data=json.loads(re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', raw.decode('utf-8')),strict=False);items=data.get('postList',[]);pages.append(pg);raw_count+=len(items)
  if not items:end='empty_or_error:'+str(data.get('resultMessage'));break
  new=[x for x in items if x['logNo'] not in rows]
  if not new:end='repeated_boundary';break
  rows.update({x['logNo']:x for x in new})
  total=int(data.get('totalCount',0) or 0)
  if total and len(rows)>=total:
   # Still fetch the next page to record boundary behaviour.
   continue
 return {'categoryNo':str(cat),'name':names.get(str(cat),'전체' if str(cat)=='0' else '페이지에 표시된 카테고리'),'pages':pages,'raw_count':raw_count,'boundary':end,'rows':list(rows.values())}
full=getlist('0');cats=list(concurrent.futures.ThreadPoolExecutor(5).map(getlist,category_ids))
oldinv=json.loads((OLD/'inventory_frozen.json').read_text());oldmap={x['logNo']:x for x in oldinv['rows']}
allrows={x['logNo']:x for x in full['rows']}
for c in cats:
 for x in c['rows']:allrows.setdefault(x['logNo'],x)
rows=[]
for i,x in enumerate(allrows.values(),1):
 rows.append({'inventory_index':i,'logNo':x['logNo'],'title':urllib.parse.unquote_plus(x['title']),'url':'https://blog.naver.com/lucidwrap/'+x['logNo'],'publication_date':x.get('addDate'),'categoryNo':str(x['categoryNo']),'category_name':names.get(str(x['categoryNo']),''),'original_case':oldmap.get(x['logNo'],{}).get('excluded_case'),'status':'목록 확인·재검토 대기'})
inv={'snapshot_date':'2026-12-06','scope':'공개 전체 글. 이번에는 기존 1~4 사례 포함, 제외 없음','discovered_unique':len(rows),'target_count':len(rows),'excluded_count':0,'added_since_previous':sorted(set(allrows)-set(oldmap)),'missing_since_previous':sorted(set(oldmap)-set(allrows)),'full_list_unique':len(full['rows']),'category_unique':len({x['logNo'] for c in cats for x in c['rows']}),'rows':rows}
(R/'inventory_frozen.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2));(R/'categories.json').write_text(json.dumps(cats,ensure_ascii=False,indent=2));print('INVENTORY',len(rows),'new',inv['added_since_previous'],flush=True)
# Reuse an already downloaded image only when its exact published URL still matches.
cache={}
for recfile in (OLD/'posts').glob('*/record.json'):
 rec=json.loads(recfile.read_text())
 for im in rec.get('images',[]):
  f=recfile.parent/im['local']
  if f.is_file():cache[im['url']]=f
for c in range(1,5):
 d=json.loads((B/'evidence'/f'blog_{c}_blocks.json').read_text())
 for block in d['blocks']:
  for im in block['images']:
   f=B/'evidence'/im['local_file']
   if f.is_file():cache[im['url']]=f

def bodyjob(row):
 d=R/'posts'/row['logNo'];d.mkdir()
 try:
  u='https://blog.naver.com/PostView.naver?'+urllib.parse.urlencode({'blogId':'lucidwrap','logNo':row['logNo'],'redirect':'Dlog','widgetTypeCall':'true','noTrackingCode':'true','directAccess':'false'})
  raw=fetch(u);(d/'page.html').write_bytes(raw);soup=BeautifulSoup(raw,'html.parser');main=soup.select_one('.se-main-container');legacy=False
  if main is None:main=soup.select_one('#postViewArea');legacy=True
  if main is None:raise ValueError('본문 컨테이너 없음')
  comps=[main] if legacy else main.select('.se-component');blocks=[];ims=[];videos=[]
  for co in comps:
   cl=' '.join(co.get('class',[]));lines=[x.get_text('',strip=False).replace('\u200b','').strip() for x in co.select('.se-text-paragraph')]
   if legacy:lines=co.get_text('\n',strip=False).splitlines()
   ids=[]
   for el in co.find_all('img'):
    url=el.get('data-lazy-src') or el.get('src')
    if not url or url.startswith('data:'):continue
    idx=len(ims)+1;ims.append({'index':idx,'url':html.unescape(url),'local':f'images/{idx:03d}.jpg','alt':el.get('alt','')});ids.append(idx)
   if 'video' in cl:videos.append({'block':len(blocks)+1,'text':co.get_text(' ',strip=True)})
   if lines or ids or 'video' in cl:blocks.append({'order':len(blocks)+1,'kind':cl,'lines':lines,'images':ids,'bold_count':len(co.find_all(['b','strong']))})
  title=soup.select_one('.se-title-text') or soup.select_one('.pcol1.itemSubjectBoldfont');pub=soup.select_one('.se_publishDate') or soup.select_one('.date.fil5')
  if not blocks:raise ValueError('본문 블록 없음')
  rec={**row,'title':title.get_text(' ',strip=True) if title else row['title'],'published_exact':pub.get_text(' ',strip=True) if pub else row['publication_date'],'retrieved_date':'2026-12-06','parser':'legacy' if legacy else 'smarteditor','blocks':blocks,'images':ims,'video_components':videos,'live_body_retrieved':True,'body_sha256':hashlib.sha256(json.dumps(blocks,ensure_ascii=False).encode()).hexdigest(),'review_status':'pending'}
  oldf=OLD/'posts'/row['logNo']/'record.json'
  if oldf.exists():
   prev=json.loads(oldf.read_text());rec['body_and_image_sequence_equal_to_previous']=[(b['lines'],b['images']) for b in blocks]==[(b['lines'],b['images']) for b in prev['blocks']] and [im['url'] for im in ims]==[im['url'] for im in prev['images']]
  (d/'images').mkdir();reused=0;failed=[]
  for im in ims:
   try:
    if im['url'] in cache:shutil.copy2(cache[im['url']],d/im['local']);im['retrieval']='matching_url_saved_image';reused+=1
    else:(d/im['local']).write_bytes(fetch(im['url']));im['retrieval']='downloaded_2026-12-06'
    with Image.open(d/im['local']) as img:im['width'],im['height']=img.size
   except Exception as e:im['error']=str(e);failed.append(im['index'])
  font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',14);sheets=[]
  for start in range(0,len(ims),36):
   chunk=ims[start:start+36];sheet=Image.new('RGB',(1440,45+((len(chunk)+5)//6)*194),'#f4f4f4');draw=ImageDraw.Draw(sheet);draw.text((10,10),f'{row["logNo"]} images {start+1}-{start+len(chunk)} / {len(ims)}',fill='black',font=font)
   for j,im in enumerate(chunk):
    xx=(j%6)*240;yy=45+(j//6)*194
    if 'error' not in im:
     with Image.open(d/im['local']) as original:
      pic=ImageOps.exif_transpose(original).convert('RGB');pic.thumbnail((232,163));sheet.paste(pic,(xx+4+(232-pic.width)//2,yy+(163-pic.height)//2))
    else:draw.text((xx+5,yy+40),'UNAVAILABLE',fill='red',font=font)
    draw.text((xx+5,yy+166),f'{im["index"]:03}',fill='black',font=font)
   name=f'sheet_{start//36+1:02}.jpg';sheet.save(d/name,quality=88);sheets.append(name)
  rec.update({'sheets':sheets,'saved_images_reused':reused,'failed_images':failed,'image_scope':'本文は当日取得。公開URLが一致する画像は既存保存画像を再利用し、連絡板を再生成。新URLのみ当日取得。','status':'본문·사진 준비 완료' if not failed else '사진 일부 접근 불가'})
  rec['image_scope']='본문은 당일 재수집. 공개 URL이 일치하는 이미지는 기존 저장본으로 연락판 재생성, 새 URL은 당일 다운로드.'
  (d/'record.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2))
  txt=[f'# {rec["title"]}',f'URL: {row["url"]}',f'게시일: {rec["published_exact"]}',f'게시 이미지 {len(ims)} / 동영상 구성요소 {len(videos)}','']
  for bl in blocks:txt+=[f'[블록 {bl["order"]}; 사진 '+','.join(map(str,bl['images']))+']']+bl['lines']+['']
  (d/'본문.txt').write_text('\n'.join(txt));return {'logNo':row['logNo'],'status':'ready','images':len(ims),'sheets':len(sheets),'failed_images':failed,'reused_images':reused}
 except Exception as e:
  (d/'error.json').write_text(json.dumps({'url':row['url'],'error':str(e)},ensure_ascii=False,indent=2));return {'logNo':row['logNo'],'status':'failed','reason':str(e)}
results=[]
for i,result in enumerate(concurrent.futures.ThreadPoolExecutor(5).map(bodyjob,rows),1):
 results.append(result)
 if i%20==0 or i==len(rows):print('READY',i,'/',len(rows),'failed',sum(x['status']=='failed' for x in results),flush=True)
(R/'collection_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
# 3 disjoint ranges, newest first, including the four anchor posts.
for name,start,end in [('recent',0,67),('middle',67,134),('early',134,len(rows))]:
 (R/f'assignment_{name}.json').write_text(json.dumps(rows[start:end],ensure_ascii=False,indent=2))
print('DONE',sum(x['status']=='ready' for x in results),'posts',sum(x.get('images',0) for x in results),'images',sum(x.get('sheets',0) for x in results),'sheets',flush=True)
