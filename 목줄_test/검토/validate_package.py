"""Offline checks. Reads only files under this package; no network or source-folder access."""
from pathlib import Path
import hashlib,json,re,sys,collections
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parent.parent
errors=[];counts=collections.Counter()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def check_ref(parent,ref,where):
 if not isinstance(ref,str):errors.append([where,'not a string path']);return
 p=(parent/ref).resolve()
 if Path(ref).is_absolute() or not p.is_relative_to(ROOT):errors.append([where,'outside package',ref])
 elif not p.exists():errors.append([where,'missing',ref])
 counts['references_checked']+=1
required=['14_AI초안작성과검수_지침.md','12_전문설명과차량도입_가이드.md','13_필름기술_핵심참조.md','기술자료/00_출처와적용범위.md','기술자료/01_전체부분랩핑.md','기술자료/02_외장PPF.md','기술자료/03_실내윈드쉴드.md','기술자료/04_차종조사와도입.md','기술자료/검증_범위.md','기술자료/출처목록.json','전문성_작성예시/README.md','11_본문작성과파일출력_기준.md','사례5-6_개선근거/README.md','09_사진선택과배치_가이드.md','10_가이드변경_결정표.md','추가분석근거/README.md','추가분석근거/게시물_전체목록.json','START_HERE.md','FIRST_MESSAGE.txt','AGENTS.md','PACKAGE_CONTENTS.md','00_시작안내.md','01_문체와구성_가이드.md','02_원본에서게시물로_비교분석.md','03_시공구분과_사실검증.md','04_네이버검색_작성원칙.md','05_작업입력_양식.txt','06_초안출력_형식.md','07_최종검토_체크리스트.md','08_현재매장정보.md','reference_cases/README.md','evidence/README.md','새작업/README.md','검토/독립성_검토결과.md']
required += ['15_피드백반영과유지보수.md','16_ChatGPT_Plus_인수인계.md','프로젝트지침.txt','작업인계_양식.txt','PLUS_UPLOAD/01_통합작성가이드.md','PLUS_UPLOAD/02_운영메모.md','PLUS_UPLOAD/03_현재매장정보.md','검토/Plus_인수인계검토.md']
for name in required:check_ref(ROOT,name,'required')
for p in ROOT.rglob('*'):
 if p.is_symlink():errors.append([str(p.relative_to(ROOT)),'symlink'])
 if not p.is_file():continue
 counts['files']+=1;counts['bytes']+=p.stat().st_size
 if p.suffix not in ['.md','.txt','.json']:continue
 try:s=p.read_text(encoding='utf-8')
 except Exception as e:errors.append([str(p.relative_to(ROOT)),'encoding',str(e)]);continue
 counts['text_files']+=1
 path_text=re.sub(r'https?://[^\s\"<>]+','',s)
 if re.search(r'/Users/|/private/|/home/|file://|[A-Z]:\\',path_text):errors.append([str(p.relative_to(ROOT)),'absolute machine path'])
 if p.suffix in ['.md','.txt']:
  for ref in re.findall(r'!?\[[^\]]*\]\(([^\n)]+)\)',s):
   if ref.startswith(('https://','http://','mailto:','#')):continue
   check_ref(p.parent,ref.split('#')[0],str(p.relative_to(ROOT)))
  for ref in re.findall(r'`((?:reference_cases/|evidence/|\.\./reference_cases/)[^`\n]+\.(?:jpeg|jpg|md|txt))`',s):check_ref(p.parent,ref,str(p.relative_to(ROOT)))
for i,total in enumerate([198,214,182,185],1):
 check_ref(ROOT,f'reference_cases/{i}/description.txt','case input')
 data=json.loads((ROOT/'evidence'/f'blog_{i}_blocks.json').read_text())
 images=[im for b in data['blocks'] for im in b['images']]
 counts['published_images']+=len(images)
 for im in images:check_ref(ROOT/'evidence',im['local_file'],'published image')
 catalog=json.loads((ROOT/'evidence'/f'사진목록_{i}.json').read_text())
 if len(catalog)!=total:errors.append([i,'catalog count',len(catalog),total])
 for row in catalog:
  counts['historical_photo_records']+=1
  check_ref(ROOT/'evidence',row['contact_sheet'],'contact sheet')
  if row['included_full_resolution']:
   counts['included_originals']+=1
   check_ref(ROOT/'evidence',row['package_original_file'],'included original')
  elif row['package_original_file'] is not None:errors.append([i,row['index'],'omitted original has fake path'])
 for p in (ROOT/'reference_cases'/str(i)/'image').iterdir():
  if p.name not in {x['historical_filename'] for x in catalog if x['included_full_resolution']}:errors.append([str(p.relative_to(ROOT)),'uncatalogued original'])
if counts['published_images']!=297 or counts['included_originals']!=34:errors.append(['unexpected image totals'])
# Verify the additional complete public-post corpus without external access.
ledger=json.loads((ROOT/'추가분석근거/게시물_전체목록.json').read_text())
rows=ledger['rows']; active=[r for r in rows if r['status']!='기존 사례 제외']
if len(rows)!=200 or len(active)!=196 or len({r['logNo'] for r in rows})!=200:errors.append(['corpus inventory counts'])
for row in active:
 folder=ROOT/'추가분석근거/게시물'/row['logNo']
 for name in ['본문.txt','분석.md','구조와확인기록.json']:check_ref(folder,name,'corpus post')
 data=json.loads((folder/'구조와확인기록.json').read_text())
 if row['status']=='완료' and (not data['text_read'] or set(data['sheets_read'])!={x.name for x in folder.glob('sheet_*.jpg')}):errors.append([row['logNo'],'review coverage'])
 for im in data['images']:check_ref(folder,im['contact_sheet'],'corpus image sheet')
 counts['additional_posts']+=1;counts['additional_image_elements']+=len(data['images']);counts['additional_sheets']+=len(list(folder.glob('sheet_*.jpg')))
if counts['additional_image_elements']!=7846 or counts['additional_sheets']!=323:errors.append(['corpus image totals'])
# Current 2026-12-06 re-review is separate from the preserved previous 196-post corpus.
review_root=ROOT/'재검토근거_2026-12-06'
check_ref(review_root,'README.md','current review')
check_ref(review_root,'게시물_전체목록.json','current review')
current=json.loads((review_root/'게시물_전체목록.json').read_text())
if current['target_count']!=200 or current['completed']!=200 or current['partial']!=0 or current['inaccessible']!=0 or current['excluded_count']!=0:errors.append(['current review totals'])
if len(current['rows'])!=200 or len({x['logNo'] for x in current['rows']})!=200:errors.append(['current review unique IDs'])
for row in current['rows']:
 folder=review_root/'게시물'/row['logNo']
 for name in ['본문.txt','분석.md','구조와재검토.json']:check_ref(folder,name,'current post')
 data=json.loads((folder/'구조와재검토.json').read_text())
 if not data['text_read'] or set(data['sheets_read'])!={x.name for x in folder.glob('sheet_*.jpg')}:errors.append([row['logNo'],'current review coverage'])
 for im in data['images']:check_ref(folder,im['contact_sheet'],'current image sheet')
 counts['rereview_posts']+=1;counts['rereview_image_elements']+=len(data['images']);counts['rereview_sheets']+=len(data['sheets_read'])
 counts['rereview_unplayed_video_posts']+=bool(data['video_components'])
if counts['rereview_posts']!=200 or counts['rereview_image_elements']!=8147 or counts['rereview_sheets']!=333:errors.append(['current review image totals'])

# The improved historical examples are optional references, not new-job inputs.
class BlogHTML(HTMLParser):
 def __init__(self):super().__init__();self.in_main=False;self.text=[];self.images=[];self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='main':self.in_main=True
  if self.in_main and tag=='img':self.images.append(a.get('src',''))
  if self.in_main and tag=='a':self.links.append(a.get('href',''))
 def handle_endtag(self,tag):
  if tag=='main':self.in_main=False
 def handle_data(self,data):
  if self.in_main:self.text.append(data)
def normalized(s):return re.sub(r'\s+','',s)
for case in [5,6]:
 folder=ROOT/'전문성_작성예시'/str(case)
 for name in ['초안전체.md','게시용본문.txt','작성자료.json','이미지포함.html','description.txt','출력검증.json']:
  check_ref(folder,name,'improved example')
 data=json.loads((folder/'작성자료.json').read_text());blocks=data['blocks']
 names=[b['filename'] for b in blocks if b['type']=='image']
 total=len(names)
 if total==0:errors.append([case,'empty example photos'])
 repeated={n:[i+1 for i,v in enumerate(names) if v==n] for n,count in collections.Counter(names).items() if count>1}
 reuse=data.get('photo_reuse',[])
 if {row['filename']:row['positions'] for row in reuse}!=repeated or any(not row.get('reason') for row in reuse):errors.append([case,'unexplained photo reuse'])
 if names!=data['photo_order'] or len(names)!=total:errors.append([case,'improved photo order/count'])
 rebuilt=[]
 for block in blocks:
  if block['type']=='image':rebuilt.append('[사진: '+block['filename']+']')
  elif block['type']=='link':rebuilt.append('['+block['text']+']('+block['url']+')')
  else:rebuilt.append(block['text'])
 txt=(folder/'게시용본문.txt').read_text().strip()
 md=(folder/'초안전체.md').read_text().split('[본문 시작]',1)[1].split('[본문 끝]',1)[0].strip()
 if txt!=md or txt!='\n\n'.join(rebuilt):errors.append([case,'canonical body mismatch'])
 parser=BlogHTML();parser.feed((folder/'이미지포함.html').read_text())
 if parser.images!=['image/'+n for n in names]:errors.append([case,'HTML photo order'])
 if normalized(''.join(parser.text))!=normalized(''.join(b['text'] for b in blocks if b['type']!='image')):errors.append([case,'HTML body mismatch'])
 if parser.links!=[b['url'] for b in blocks if b['type']=='link']:errors.append([case,'HTML links'])
 for ref in parser.images:check_ref(folder,ref,'improved HTML image')
 actual_images={f.name for f in (folder/'image').iterdir() if f.is_file()}
 if actual_images!=set(names):errors.append([case,'improved image files'])
 proof=json.loads((folder/'출력검증.json').read_text())
 check_ref(folder.parent/'pdf',proof['pdf_file'],'improved PDF')
 if digest(folder.parent/'pdf'/proof['pdf_file'])!=proof['pdf_sha256']:errors.append([case,'PDF differs from reviewed hash'])
 if proof['photo_count']!=total or [x['filename'] for x in proof['rendered_photo_order']]!=names:errors.append([case,'PDF recorded photo order'])
 if not all(proof[k] for k in ['body_text_equal_after_layout_normalization','links_preserved','images_match_source_bytes']):errors.append([case,'PDF recorded checks'])
 if not proof['visual_review'].startswith('passed:') or proof['visual_review_pages']!=list(range(1,proof['pages']+1)):errors.append([case,'PDF recorded visual review'])
 counts['improved_examples']+=1;counts['improved_example_photos']+=len(names);counts['improved_unique_example_photos']+=len(set(names))
 # PDF content is not re-extracted by this standard-library checker. The hash binds it to the recorded rendering review.

# Technical knowledge is offline-readable; external URLs are provenance, not files to fetch.
source_index=json.loads((ROOT/'기술자료/출처목록.json').read_text())
source_rows=source_index['source_records']
if len({x['url'] for x in source_rows})!=len(source_rows) or source_index['unique_urls']!=len(source_rows):errors.append(['source URL index count'])
for row in source_rows:
 if not row['url'].startswith('https://') or not row['checked_date']:errors.append(['source provenance',row])
 for name in row['records']:check_ref(ROOT/'기술자료',name,'technical source record')
counts['technical_source_urls']=len(source_rows)
counts['primary_source_urls']=sum(x['kind']=='manufacturer_or_automaker_primary' for x in source_rows)

manifest=ROOT/'검토'/'파일목록_SHA256.json'
if manifest.exists() and '--skip-manifest' not in sys.argv:
 listed=json.loads(manifest.read_text())['files']
 actual={p.relative_to(ROOT).as_posix():digest(p) for p in ROOT.rglob('*') if p.is_file() and p!=manifest}
 if listed!=actual:errors.append(['manifest mismatch','missing',sorted(set(listed)-set(actual)),'added',sorted(set(actual)-set(listed)),'changed',[k for k in listed.keys()&actual.keys() if listed[k]!=actual[k]]])
else:counts['manifest_pending']=1
print(json.dumps({'ok':not errors,'counts':dict(counts),'errors':errors},ensure_ascii=False,indent=2))
sys.exit(bool(errors))
