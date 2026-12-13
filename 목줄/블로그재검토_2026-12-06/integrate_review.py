from pathlib import Path
import json,shutil,collections,re
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';R=B/'블로그재검토_2026-12-06';P=BASE/'목줄_test';D=Path('/private/tmp/lucid_revisit_guides')
inv=json.loads((R/'inventory_frozen.json').read_text());reviews=[]
for n in ['recent','middle','early']:
 data=json.loads(Path('/private/tmp/lucid_rereview_'+n+'.json').read_text());reviews.extend(data if isinstance(data,list) else data.values())
by={str(x['logNo']):x for x in reviews};assert len(reviews)==len(by)==200
assert set(by)=={r['logNo'] for r in inv['rows']}
E=R/'portable_evidence';E.mkdir(exist_ok=True);tot=collections.Counter();rows=[]
for row in inv['rows']:
 id=row['logNo'];src=R/'posts'/id;record=json.loads((src/'record.json').read_text());review=by[id]
 assert review['text_read'],id
 assert set(Path(x).name for x in review['sheets_read'])==set(record['sheets']),id
 assert not record['failed_images'],id
 dest=E/'게시물'/id;dest.mkdir(parents=True,exist_ok=True)
 shutil.copy2(src/'본문.txt',dest/'본문.txt')
 for name in record['sheets']:shutil.copy2(src/name,dest/name)
 images=[]
 for im in record['images']:
  x=dict(im);x.pop('local',None);x['contact_sheet']=record['sheets'][(im['index']-1)//36];x['image_within_sheet']=(im['index']-1)%36+1;images.append(x)
 rec={k:record[k] for k in ['logNo','title','url','publication_date','published_exact','retrieved_date','blocks','video_components','body_sha256','live_body_retrieved']}
 rec.update(images=images,text_read=True,sheets_read=record['sheets'],review_status='완료: 본문 전문·전체 정지 이미지 연락판',video_played=False,image_scope='전체 게시 정지 이미지의 구도·단계·배치를 연락판에서 재열람. 미세 마감·성능 전수 확대 검증 아님.',individual_full_resolution_included=False,review=review)
 # Blocks carry numeric image indices, not external local paths.
 for block in rec['blocks']:
  for image in block.get('images',[]):
   if isinstance(image,dict):image.pop('local',None)
 text=json.dumps(rec,ensure_ascii=False,indent=2);assert '/Users/' not in text and '/private/' not in text,id
 (dest/'구조와재검토.json').write_text(text)
 def pretty(v):return json.dumps(v,ensure_ascii=False,indent=2) if isinstance(v,(dict,list)) else str(v)
 md=f'# {row["title"]}\n\n[게시물 원문]({row["url"]}) · 게시일 {record["published_exact"]} · 재열람 2026-12-06\n\n'
 for key,label in [('construction_type','시공·글 유형'),('style_era','시기와 말투'),('stage_sequence','전개와 단계'),('photo_groups','사진 묶음'),('close_observation','장면과 설명'),('ending','마무리'),('explicit_before_after','전후 비교 여부'),('imitate_or_not','적용·제외 판단'),('evidence_block_or_image_indexes','근거 위치')]:
  md+='## '+label+'\n\n'+pretty(review.get(key,'개별 구조 기록 참조'))+'\n\n'
 md+='## 실제 확인 범위\n\n본문 전문과 아래 연락판 전체를 실제 읽었다. 영상은 재생하지 않았고, 사진의 미세 마감·제품 성능을 전수 검증한 것은 아니다.\n\n'
 md+='\n'.join(f'- [{n}]({n})' for n in record['sheets']) or '게시된 정지 이미지 없음.'
 (dest/'분석.md').write_text(md+'\n')
 row=dict(row);row.update(status='완료',construction_type=review['construction_type'],published_exact=record['published_exact'],image_elements=len(images),sheets=len(record['sheets']),video_components=len(record['video_components']),text_read=True,all_still_image_sheets_read=True)
 rows.append(row);tot['completed']+=1;tot['image_elements']+=len(images);tot['sheets']+=len(record['sheets']);tot['video_posts']+=bool(record['video_components']);tot['video_components']+=len(record['video_components']);tot['saved_images_reused']+=record['saved_images_reused']
ledger={**{k:v for k,v in inv.items() if k!='rows'},'completed':200,'partial':0,'inaccessible':0,'scope_limit':'본문 전문·게시 정지 이미지 구성. 영상 미재생, 미세 마감 전수 확대 검증 아님.','totals':dict(tot),'rows':rows}
(E/'게시물_전체목록.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2))
(R/'reviews/전체재검토.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2))
summary='# 전체 게시물 재검토 — 2026-12-06\n\n이번에는 기존 1~4 사례도 포함해 공개 목록 전체를 다시 확인했다. 과거 12-04 분석(200개 발견·기존4개 제외·196개 분석)과 별도의 기록이며 이전 결과를 덮어쓰지 않는다.\n\n'
summary+='| 항목 | 수 |\n|---|---:|\n| 전체 목록 발견·중복 제거 | 200 |\n| 이번 제외 | 0 |\n| 이번 대상 | 200 |\n| 본문·게시 정지 이미지 구성 재검토 완료 | 200 |\n| 해당 범위 부분 확인 | 0 |\n| 게시물 접근 불가 | 0 |\n'
summary+=f'\n게시 이미지 요소 {tot["image_elements"]:,}개(배너·지도·스티커 포함)를 연락판 {tot["sheets"]}장에서 모두 살폈다. {tot["video_posts"]}개 글의 동영상 요소 {tot["video_components"]}개는 재생하지 않았다. 영상 내용까지 분석 완료라는 뜻이 아니며, 이미지도 모든 원본을 최대 배율로 확대해 미세 마감을 검사한 것은 아니다.\n\n'
summary+=f'본문·목록은 당일 웹에서 다시 읽었다. 게시 이미지 URL을 현재 본문과 대조하여 일치하는 저장 이미지 {tot["saved_images_reused"]:,}개를 재사용했고, 새로운 URL {tot["image_elements"]-tot["saved_images_reused"]}개를 내려받아 연락판을 다시 만들었다. 모든 이미지 파일을 당일 새로 내려받았다고 주장하지 않는다. 사진 접근 실패는 0개다.\n\n'
summary+='## 목록 확인 방법\n\n전체 글 목록과 각 카테고리의 페이지를 끝 경계까지 읽고 logNo로 중복을 제거했다. 전체 글 목록의 고유 ID 200개와 카테고리 합집합 200개가 일치한다. 이전 목록 대비 신규·누락 ID는 없다. 0개 공지 카테고리의 목록 응답은 정상 목록이 아니어서 빈 상태를 별도 기록했고, 전체 목록과 다른 카테고리의 200개 대응으로 누락을 교차 점검했다. 삭제·비공개·발견되지 않은 글까지 포함한다고 주장하지 않는다.\n\n'
catdata=json.loads((R/'categories.json').read_text());summary+='| 카테고리 | 고유 글 수 |\n|---|---:|\n'
for cat in catdata:summary+=f'| {cat["name"]} | {len({x["logNo"] for x in cat.get("rows",[])})} |\n'
summary+='\n제목·게시일·URL·시공 종류·상태·사진/영상 수는 [전체 목록](게시물_전체목록.json)에 있다. 아래 글별 목록에서 본문·분석·연락판을 확인할 수 있다. 제목이나 요약만 읽은 글을 완료로 처리하지 않았다.\n\n## 재검토에서 바뀐 판단\n\n- 설명을 짧게 만든다는 이유로 공정을 몇 장으로 압축했던 기준을 폐기했다. 같은 부위도 펼침→면이 잡힘→가장자리처럼 단계가 다르면 남긴다.\n- 최근 네 사례의 차량 애정·실제 사연→준비→여러 부위 작업→완성 흐름을 중심으로 한다. 짧은 시각적 줄은 짧은 내용이나 단문 나열을 뜻하지 않는다.\n- 여러 사진 뒤에 공통 설명을 붙이는 리듬을 살리고, 같은 원리·끝선·중요성 설명은 반복하지 않는다.\n- 투명 PPF는 마지막 비교를 기본에서 제외한다. 과거 RS7 등 일부 비교 사례가 있으므로 ‘원래 모든 글에 비교가 없었다’는 결론은 아니다. 최신 사용자 선택을 우선 적용한다.\n- 무광·컬러 PPF와 전체 랩핑은 확인된 변화·실제 전후·유사 구도가 있을 때만 비교를 선택한다. 원문에서도 항상 끝 비교가 있는 것은 아니다.\n- 일부 원문의 사진/문장 순서 오류, 시공 혼합, 성능 과장, 현재성 없는 안내까지 닮게 만들지 않는다.\n\n## 범위와 사실의 한계\n\n원본 후보가 없는 추가 게시물에서는 게시된 사진의 구성만 관찰했다. 원래 담당자가 보지 못한 후보를 왜 제외했는지는 알 수 없다. 선명도·중복·설명 적합성 기준은 새 작업에 적용할 편집 제안이다. 글의 기술·경력·고객·보증 주장을 독립 사실로 검증한 조사도 아니다.\n\n기존 추가196개 중 본문/사진 순서 비교가 같은 것은195개, 변경된 글은 [수상 공지](https://blog.naver.com/lucidwrap/224010323941) 1개다. 변경된 머리글·수상표·캡션·하단 운영/AS 문구를 실제 읽었다. 영업시간의 기존 플레이스 기록과 충돌은 08에 표시하고 현재값으로 자동 사용하지 않는다. 원래4개는 이번 현재 본문과 사진301요소로 재검토했으며, 이전 참고영역의297요소 기록은 당시 자료로 보존했다.\n\n## 글별 자료\n\n'
for row in rows:summary+=f'- [{row["inventory_index"]}. {row["title"]}](게시물/{row["logNo"]}/분석.md) · [본문](게시물/{row["logNo"]}/본문.txt)\n'
(E/'README.md').write_text(summary)
# Agent summaries are optional evidence; remove producer-only local paths.
for name in ['recent_종합','middle','early']:
 src=Path('/private/tmp/lucid_rereview_'+name+'.md')
 if src.exists():
  text=src.read_text();text=re.sub(r'/private/tmp/lucid_rereview_[^`\s]+','분할 재검토 기록',text);text=text.replace('`블로그재검토_2026-12-06/assignment_recent.json`','최신순 1–67번 배정 목록')
  (E/('분할검토_'+name+'.md')).write_text(text)
# Add direct evidence to actionable guides.
p=D/'09_사진선택과배치_가이드.md';s=p.read_text();s+='''

## 다시 읽은 공정 사진의 구체 근거

- [G70 전체 랩핑](https://blog.naver.com/lucidwrap/223603138001): 탈거→큰 면→측면→범퍼 마스킹·부착→복원을 길게 보여준다. 전후 두 장만으로 작업을 대체하지 않는 근거다.
- [G63 부분 랩핑](https://blog.naver.com/lucidwrap/223199767122): 보닛 사진27~34는 펼침·면 작업·여유분·엠블럼 구멍으로 나뉜다. 같은 패널을 여러 번 보여줘도 단계가 다르면 의미가 있다.
- [F355 PPF](https://blog.naver.com/lucidwrap/223106713842): 엔진커버15~18에서 보호·필름·슬롯별 진행을 보여주고40~41에서 같은 부위 결과로 돌아온다. 공정을 생략하고 완성 사진만 넣지 않는다. 세부 공법은 새 작업 근거가 있을 때만 쓴다.
- [실내 PPF](https://blog.naver.com/lucidwrap/223432985416): 위치 소개4~12→작업13~35→완성36~44→외관45. 작업 범위가 실내라면 그 부위의 진행을 충분히 보여준다.
- [RS7 투명 PPF](https://blog.naver.com/lucidwrap/223260418046): 원문 후반에 실제 전후 표현이 있지만 이후 완성 갤러리가 더 이어진다. 과거 예외가 있어도 현재 사용자의 투명 PPF 비교 제외 지시가 우선이다.

숫자는 각 게시물의 게시 이미지 순번이다. 새 작업 장수·공정 수의 할당량이 아니며 해당 사진 원본 후보의 선택 이유를 안다는 뜻도 아니다.
''';p.write_text(s)
p=D/'10_가이드변경_결정표.md';s=p.read_text();s+='''

## 2026-12-06 전체 200개 재검토 후 현재 결정 — 위의 이전 결정보다 우선

| 결정 | 바뀐 실행 기준 | 근거 성격 |
|---|---|---|
| 유지 | 기존 네 사례의 차량 애정·제공된 고객 이야기·친근한 연결 어미·짧은 시각적 줄 | 전체 재검토 중 최근 시공형과 원래4개 재대조 |
| 폐기 | ‘핵심2~4개’ 선택으로 작업 흐름을 압축하던 편집 제안 | 원문은 부위·단계를 충분히 이어 보여줌. 설명을 줄이는 것과 사진 단계 삭제를 구분 |
| 수정 | 투명 PPF 마지막 비교 제외. 완성 근접·전경으로 마침 | 최신 사용자 지시. 원문 다수의 완성 갤러리와도 부합하나 모든 과거 글에 비교가 없었다는 뜻은 아님 |
| 추가 | 같은 패널의 필름 펼침·면 작업·가장자리 등 다른 상태를 의미 있는 연속 사진으로 분류 | G63 223199767122, F355 223106713842, G70 223603138001 등 |
| 구분 | 전체 랩핑·무광·컬러는 실제 전후가 있을 때 선택 비교; 실내는 해당 부위 진행·마감 | 본문에 공개된 시공 종류와 사진의 실제 역할 기준 |
| 유지 | 여러 사진에 설명을 묶고, 모든 사진에 같은 원리·교훈을 강제하지 않음 | 원래4개와 최근 글의 사진/문단 묶음 반복 |
| 수정 | 일부 원문의 설명-사진 순서 오류, 혼합시공·과장·현재성 없는 정보는 재현 제외 | 문체 재현보다 사진 대응·사실·시공 구분 우선 |
| 추가 | 수상공지의 새 운영시간과 기존 플레이스 기록 충돌을 08에 기록 | 블로그 본문은 당일 확인, 플레이스는 새로 확인하지 않음 |

[전체 목록·글별 재검토](재검토근거_2026-12-06/README.md)에 출처·사진순번·확인 범위를 보존한다. 가이드만으로 새 글을 쓰고 과거 사례는 선택 참고로 둔다. 네이버 공식 검색·제조사 기술자료의 확인 날짜는 이번 문체 검토일로 바꾸지 않는다.
''';p.write_text(s)
# Deploy verified evidence and staged guide files, preserving backups already created before this run.
for root in [B,P]:
 target=root/'재검토근거_2026-12-06';shutil.copytree(E,target,dirs_exist_ok=True)
 for src in D.iterdir():shutil.copy2(src,root/src.name)
 for c in [5,6]:
  target=root/'전문성_작성예시'/str(c)
  if target.exists():shutil.rmtree(target)
  shutil.copytree(R/'output'/str(c),target);shutil.copy2(R/str(c)/'사진흐름_수정메모.md',target/'사진흐름_수정메모.md')
 target=root/'전문성_작성예시/pdf'
 if target.exists():shutil.rmtree(target)
 shutil.copytree(R/'output/pdf',target)
 notes='''# 공정 흐름을 복원한 최신 작성 예시

개정일: 2026-12-06. 과거 5·6번의 예시이며 새 작업 입력이 아니다. 공정 사진을 몇 장으로 압축하던 구성을 수정했다. 설명은 필요한 장면에 묶고, 실제 작업의 준비·진행·완성은 충분히 보여준다.

- [5번 전체 초안](5/초안전체.md) · [사진 포함 HTML](5/이미지포함.html): 사진12회·고유12장, PDF4쪽. 투명 PPF 마지막 전후 비교를 삭제했다. 전 사진은 범퍼 수리 후·PPF 재시공 전이다.
- [6번 전체 초안](6/초안전체.md) · [사진 포함 HTML](6/이미지포함.html): 사진25회·고유24장, PDF8쪽. 표면 준비와 보닛·펜더·측면·앞뒤 범퍼·스포일러·미러·중앙화면을 보여준다. 외장 무광의 마지막 앞사선 비교 한 쌍만 선택했다.

'''
 for c in [5,6]:
  proof=json.loads((R/'output'/str(c)/'출력검증.json').read_text());notes+=f'- [{c}번 PDF](pdf/{proof["pdf_file"]})\n'
 notes+='\n③ 하나의 본문에서 TXT·HTML·JSON·PDF를 만들었다. 최종12페이지를 실제 렌더로 확인했다. 다음 채팅은 이 제작 검토 기록을 자신이 직접 검토한 일로 말하지 않는다. 선택 사진의 바이트는 원본과 같고 번호판 가림 등 게시 전 확인은 각 초안⑥에 있다. 실제 새 채팅 테스트나 외부 게시는 하지 않았다.\n\n원문 description.txt는 당시 기록이며 이번 지시가 아니다. 원본 후보 전체는 동봉하지 않았고 선택 사진만 들어 있다. 과거 고객·제품·공정을 새 작업의 사실로 옮기지 않는다. 기술·검색 공식 정보와 매장 정보는 기존 확인일과 08의 충돌 기록을 따른다.\n'
 (root/'전문성_작성예시/README.md').write_text(notes)
for src in D.iterdir():shutil.copy2(src,R/'개정가이드'/src.name)
(R/'README.md').write_text('# 전체 블로그 재검토와 공정 흐름 개정\n\n2026-12-06. 공개200개를 기존4개 포함해 다시 읽었다. [재검토 결과](portable_evidence/README.md), [5번 초안](output/5/초안전체.md), [6번 초안](output/6/초안전체.md)을 참고한다. 원본1~6과 수정 전 가이드·ZIP을 보존했다. 최종 패키지 검증 기록은 검증/최종패키지_검증.json에 남긴다.\n')
print(json.dumps(dict(tot),ensure_ascii=False))
