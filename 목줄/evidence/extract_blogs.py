from pathlib import Path
import re,html,json,urllib.request,concurrent.futures
from html.parser import HTMLParser
root=Path(__file__).parent
class Attr(HTMLParser):
 def __init__(self,s):super().__init__();self.attrs={};self.feed(s)
 def handle_starttag(self,t,a):self.attrs=dict(a)
def plain(s):
 s=re.sub(r'<br\s*/?>','\n',s)
 return html.unescape(re.sub('<[^>]+>','',s)).replace('\u200b','').strip()
ids=['224355743998','224414630957','224472899684','224351196218']
for i,id in enumerate(ids,1):
 s=(root/f'blog_{i}.html').read_text(); blocks=[];imno=0
 for chunk in re.split(r'<div class="se-component ',s[s.index('se-main-container'):])[1:]:
  kind=chunk.split('"',1)[0]
  ps=[plain(x) for x in re.findall(r'<p\b[^>]*class="se-text-paragraph[^"]*"[^>]*>(.*?)</p>',chunk,re.S)]
  imgs=[]
  for tag in re.findall(r'<img\b[^>]*>',chunk):
   a=Attr(tag).attrs
   if 'se-image-resource' not in a.get('class',''):continue
   imno+=1;u=a.get('data-lazy-src') or a.get('src');imgs.append({'index':imno,'url':u,'filename':u.split('/')[-1].split('?')[0],'local_file':f'blog_images_{i}/{imno:03d}.jpg'})
  if ps or imgs:blocks.append({'order':len(blocks)+1,'kind':kind,'lines':ps,'images':imgs})
 title=plain(re.search(r'<title>(.*?)</title>',s,re.S).group(1))
 data={'case':i,'url':f'https://blog.naver.com/lucidwrap/{id}','checked':'2026-12-03','title':title,'blocks':blocks}
 (root/f'blog_{i}_blocks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
 lines=[f'# 사례 {i} 게시물 열람 기록',f'출처: {data["url"]}',f'확인일: 2026-12-03',f'제목: {title}','사용자 소유 블로그의 비교 분석용 내부 기록. 신규 원고에 문장을 복사하지 않는다.','']
 for b in blocks:
  lines.append(f'## 블록 {b["order"]} {b["kind"]}')
  for im in b['images']:lines.append(f'[게시 사진 {im["index"]}: {im["filename"]}]')
  lines.extend(b['lines']);lines.append('')
 (root/f'blog_{i}_읽기기록.md').write_text('\n'.join(lines))
 print(i,title,'components',len(blocks),'images',imno,'chars',sum(len(x) for b in blocks for x in b['lines']))
 (root/f'blog_images_{i}').mkdir(exist_ok=True)
 images=[im for b in blocks for im in b['images']]
 def get(im):
  p=root/im['local_file']
  if p.exists():return None
  try:
   with urllib.request.urlopen(urllib.request.Request(im['url'],headers={'User-Agent':'Mozilla/5.0','Referer':data['url']}),timeout=25) as r:p.write_bytes(r.read())
   return None
  except Exception as e:return {'image':im['index'],'error':str(e)}
 errors=[x for x in concurrent.futures.ThreadPoolExecutor(6).map(get,images) if x]
 print('image_errors',errors)
