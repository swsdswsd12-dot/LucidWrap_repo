from pathlib import Path
import shutil,hashlib,json,re
from html.parser import HTMLParser
R=Path('/Users/melonjul/Desktop/LucidWrap/목줄/5번_AI지침적용_2026-12-08');B=R.parent.parent;O=R/'output/5'
for name in ['사진확인_기록.json','사진구간.json']:shutil.copy2(R/'5'/name,O/name)
proof=json.loads((O/'출력검증.json').read_text());review=json.loads(Path('/private/tmp/case5_ai_pdf_review.json').read_text());pdf=R/'output/pdf'/proof['pdf_file'];h=hashlib.sha256(pdf.read_bytes()).hexdigest()
assert h==proof['pdf_sha256']==review['sha256'];assert review['reviewed_pages']==list(range(1,proof['pages']+1));assert not review['issues']
proof['visual_review']='passed: 최종10쪽 렌더 개별 확인. 한글·사진 비율·문단 연결·잘림·문의 링크 표시 정상. 투명 PPF 마지막 전후 비교 없음.';proof['visual_review_pages']=review['reviewed_pages'];proof['visual_review_date']='2026-12-08';(O/'출력검증.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));shutil.copy2('/private/tmp/case5_ai_pdf_review.json',R/'검증/PDF_시각검토.json')
data=json.loads((O/'작성자료.json').read_text());names=data['photo_order'];body=(O/'게시용본문.txt').read_text().strip();full=(O/'초안전체.md').read_text();assert body==full.split('[본문 시작]',1)[1].split('[본문 끝]',1)[0].strip();assert len(names)==16==len(set(names))
assert set(names)=={f.name for f in (O/'image').iterdir() if f.is_file()}
class Reader(HTMLParser):
 def __init__(self):super().__init__();self.inside=False;self.text=[];self.images=[];self.links=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='main':self.inside=True
  if self.inside and t=='img':self.images.append(a['src'])
  if self.inside and t=='a':self.links.append(a['href'])
 def handle_endtag(self,t):
  if t=='main':self.inside=False
 def handle_data(self,s):
  if self.inside:self.text.append(s)
q=Reader();q.feed((O/'이미지포함.html').read_text());assert q.images==['image/'+n for n in names];assert re.sub(r'\s+','',''.join(q.text))==re.sub(r'\s+','',''.join(x['text'] for x in data['blocks'] if x['type']!='image'))
for ref in re.findall(r'\[[^\]]*\]\(([^\n)]+)\)',full):
 if not ref.startswith(('https://','http://','#')):assert (O/ref).exists(),ref
originals=json.loads((R/'검증/원본_SHA256.json').read_text())
for name,expected in originals.items():
 p=B/'5'/('description.txt' if name=='description.txt' else 'image/'+name);assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
(R/'README.md').write_text('''# 5번 S580 최신 지침 적용 초안

작성일:2026-12-08. 원본 설명과 실제 사진을 최신 AI 작성·검수 기준으로 다시 작성한 별도 시험 원고다.

- [여섯 부분 초안과 확인 사항](output/5/초안전체.md)
- [복사용 게시 본문](output/5/게시용본문.txt)
- [사진 포함 HTML](output/5/이미지포함.html)
- [사진 포함 PDF](output/pdf/5_벤츠S580_PPF재시공_AI지침적용.pdf)
- [사진 확인 기록](output/5/사진확인_기록.json)
- [본문 검토 메모](검증/본문_검토메모.md)
- [최종 검증](검증/최종검증.json)

사진16장과 범퍼·램프 작업 흐름을 유지하고 작업자의 미제공 의도·감정, 고객 반응, 보험 단정, 제품 성능을 추가하지 않았다. 원본25장을 연락판으로 보고 선택16장을 개별 확대 확인했다. PDF10쪽을 실제 렌더로 확인했으며 동일 본문에서 TXT·HTML·PDF를 생성했다. 번호판 등 공개 범위와 문의 경로는 게시 전 확인 목록을 따른다.

원본·기존 예시·현재 가이드와 새 채팅 패키지는 그대로 두고 이 폴더에 작성했다. 실제 새 채팅 실행·네이버 게시·검색 노출·AI 필터 시험은 하지 않았다.
''')
record={'date':'2026-12-08','canonical_body_equal':True,'html_body_and_images_equal':True,'pdf_body_and_images_equal':proof['body_text_equal_after_layout_normalization'],'pdf_sha256':h,'pdf_pages_reviewed':review['reviewed_pages'],'photos':len(names),'unique_photos':len(set(names)),'source_files_preserved':len(originals),'photo_review_scope':'25개 연락판 + 선택16개 개별확대','relative_references_exist':True,'actual_new_chat_test':False,'posted_to_naver':False,'search_or_ai_filter_test':False}
(R/'검증/최종검증.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
for name in ['prepare','refine','finalize']:shutil.copy2('/private/tmp/case5_ai_'+name+'.py',R/(name+'.py'))
print(json.dumps(record,ensure_ascii=False))
