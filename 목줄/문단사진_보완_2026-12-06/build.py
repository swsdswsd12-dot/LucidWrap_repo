from pathlib import Path
import re,json,collections,shutil
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';R=B/'문단사진_보완_2026-12-06'
def paragraphs(body):return [x.strip() for x in re.split(r'\n\s*\n',body.strip()) if x.strip() and not x.startswith('[사진:')]
def metrics(body):
 blocks=re.split(r'\n\s*\n',body.strip());runs=[];cur=[]
 for b in blocks[1:]:
  if b.startswith('[사진:'):
   if cur:runs.append(len(re.sub(r'\s+','',''.join(cur))));cur=[]
  elif not re.match(r'^\[[^]]+\]\(https?',b):cur.append(b)
 if cur:runs.append(len(re.sub(r'\s+','',''.join(cur))))
 photos=re.findall(r'^\[사진:\s*(.*?)\]$',body,re.M)
 return {'body_characters_without_spaces_title_photo_markers_link':sum(runs),'photo_placements':len(photos),'unique_photos':len(set(photos)),'max_text_run_between_photos_without_spaces':max(runs),'text_runs':len(runs)}
result={}
for c in [5,6]:
 source=B/'전문성_작성예시'/str(c);old=(source/'게시용본문.txt').read_text().strip();new=Path(f'/private/tmp/lucid_case{c}_interleave.txt').read_text().strip()
 plan=json.loads(Path(f'/private/tmp/lucid_case{c}_interleave_plan.json').read_text())
 if isinstance(plan,dict):plan=plan['photos']
 oldp=paragraphs(old);newp=paragraphs(new);assert re.sub(r'\s+','',''.join(oldp))==re.sub(r'\s+','',''.join(newp)),(c,'prose changed')
 names=re.findall(r'^\[사진:\s*(.*?)\]$',new,re.M);prior=re.findall(r'^\[사진:\s*(.*?)\]$',old,re.M)
 assert not (collections.Counter(prior)-collections.Counter(names)),(c,'removed prior placement')
 assert names==[x['filename'] for x in plan]
 files=sorted((BASE/str(c)/'image').glob('*.jpeg'))
 for k,row in enumerate(plan,1):
  assert row['filename']==files[row['index']-1].name
  row['order']=k;row['added']=row['filename'] not in prior
 before=metrics(old);after=metrics(new)
 result[str(c)]={'before':before,'after':after,'prose_unchanged':True,'all_prior_photo_placements_retained':True,'added_original_indices':[x['index'] for x in plan if x['added']],'measurement_note':'이 편집의 변화 측정용이며 향후 글의 사진 수·간격·분량 목표나 검색 노출 공식이 아니다.'}
 full=(source/'초안전체.md').read_text();current=full.split('[본문 시작]',1)[1].split('[본문 끝]',1)[0].strip();full=full.replace(current,new)
 first=full.split('## ①',1)[0]
 full=full.replace(first,f'# {c}번 문단 사이 사진 보완 초안\n\n개정일: 2026-12-06 후속 편집. 과거 작업의 선택 예시이며 새 작업의 사실로 가져오지 않는다. 직전 본문 문장을 유지하고 실제 원본 사진을 문단 사이로 나누어 배치했다.\n\n')
 special='투명 PPF이므로 마지막 전후 비교가 없다. 도입 전 사진은 범퍼 수리 후·PPF 재시공 전이며 사고 수리 전이 아니다.' if c==5 else '외장 무광 PPF와 중앙 디스플레이 작업을 다룬다. 윈드쉴드 작업은 포함하지 않는다. 확인된 시공 전19·완성133의 비교 사진과 설명은 함께 유지하며, 이 비교용 전 사진만 의도적으로 재사용한다.'
 table='## ④ 사진 배치와 설명\n\n원본 기준 `image/`. 본문 배치 '+str(len(names))+'회, 고유 사진 '+str(len(set(names)))+'장이다. 충분한 본문을 유지하면서 긴 설명 사이에 같은 단계의 사진을 넣고 앞에 모였던 사진을 나누었다. 사진 수와 간격은 이번 편집 결과이며 다음 글의 고정 기준이 아니다.\n\n'+special+'\n\n| 순서 | 원본 index | 실제 파일명 | 역할 |\n|---:|---:|---|---|\n'
 for row in plan:table+=f'| {row["order"]} | {row["index"]} | {row["filename"]} | {row["role"]} |\n'
 table+='\n[문단 사이 배치 기록](문단사진_수정메모.md)과 [사진별 배치 근거](문단사진_배치기록.json)를 함께 보존한다. 이전 [단계 근거](사진흐름_수정메모.md)의 사진 상태 판정은 참고하되 이전 수량·순서를 현재 배치로 오해하지 않는다. 새 사진은 원본 전체 연락판에서 후보를 확인하고 선택 사진을 개별 확대한 뒤 추가했다. 사진의 시공 단계는 실제 장면과 기존 확인 근거를 대조했으며 파일 번호·촬영 시간만으로 정하지 않았다.\n\n'
 full=full.split('## ④',1)[0]+table+'## ⑤'+full.split('## ⑤',1)[1]
 if '## 이번 본문 보완 메모' in full:full=full.split('## 이번 본문 보완 메모',1)[0].rstrip()
 full+='\n\n## 이번 배치 보완 메모 — 게시용 본문 밖\n\n[직전 문체 보완 기록](문체보완_비교메모.md)은 당시 본문 확장의 기록이다. 이번 편집에서는 그 본문을 그대로 유지하면서 사진을 재배치하고 추가했다. 현재 사진 순서와 수량은 ④표와 작성자료.json이 기준이다. 실제 새 채팅 실행·블로그 게시·새 웹 수집은 하지 않았다.\n'
 (R/str(c)/f'case{c}_개선초안.md').write_text(full)
 (R/str(c)/'문단사진_배치기록.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
 note=f'''# 문단 사이 사진 보완 기록\n\n개정일: 2026-12-06. 직전 본문 문장과 순서는 모두 유지했다. 사진 배치는 {before['photo_placements']}→{after['photo_placements']}회, 고유 사진은 {before['unique_photos']}→{after['unique_photos']}장으로 조정했다. 원래 사용한 사진은 모두 남겼다.\n\n가장 길게 사진 없이 이어지던 설명은 공백 제외 {before['max_text_run_between_photos_without_spaces']}→{after['max_text_run_between_photos_without_spaces']}자로 나뉜다. 제목·사진 표시·문의 링크는 이 계산에서 제외했다. 이는 편집 전후 확인 값이며 목표 분량·사진 간격이나 검색 노출 기준이 아니다.\n\n새로 추가한 원본 index: {', '.join(str(x) for x in result[str(c)]['added_original_indices'])}. 원본 연락판에서 후보의 역할을 확인하고 선택 사진은 개별 확대 확인했다. 새 그림을 생성하거나 원본을 수정하지 않았다. 작업 중·완료 장면을 섞지 않고 각 문단의 부위·단계에 맞췄다.\n\n{special}\n\n본문과 실제 사진 이름·배치 순서를 기준으로 TXT·HTML·JSON·PDF를 함께 다시 만든다. 이전 문체 보완 기록의 ‘사진 순서 유지’는 직전 편집의 범위이며 이번 재배치를 금지하는 지침이 아니다.\n'''
 (R/str(c)/'문단사진_수정메모.md').write_text(note)
(R/'검증/문단사진_비교지표.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
