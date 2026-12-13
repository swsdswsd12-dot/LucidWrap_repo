from pathlib import Path
import shutil,json
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'사진배치_보완_2026-12-04';backup=base/'백업/2026-12-04_관리멘트사진배치수정전'
proofs={c:json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]}
for c,x in proofs.items():
 assert x['visual_review'].startswith('passed:')
 assert x['visual_review_pages']==list(range(1,x['pages']+1))
notes='''# 管理 멘트·사진 배치를 보완한 최신 작성 예시

개정일: 2026-12-04. 차량 소개에서 시공자의 판단·확인된 실제 작업으로 이어지는 흐름을 강화하고, 일반적인 세차·사후관리 멘트를 시공 후기에서 제외하고 설명 사이에 적합한 사진을 분산했다. 과거 실제 5·6번 작업의 개선 예시이며 새 작업 입력이 아니다. 필수 가이드와 새 작업 자료로 작성할 수 있고 이 예시는 필요할 때만 참고한다.

'''.replace('管理','관리')
for c,x in proofs.items():
 notes+=f"- [{c}번 여섯 부분 초안]({c}/초안전체.md), [{c}번 이미지 포함 HTML]({c}/이미지포함.html), [{c}번 PDF](pdf/{x['pdf_file']})\n"
notes+=f'''
5번은 범퍼·운전석 헤드라이트의 적용 범위와 외관 연결에서 매장이 중요하게 보는 지점을 설명한다. 6번은 차량의 디자인에서 무광 선택과 부위별 작업·질감·경계의 판단으로 이어진다. 적합한 전경·작업·근접 사진을 의미 단위 사이에 배치했으며, 사진만으로 미확인 공정이나 전후 관계를 만들지 않았다.

각 description.txt는 당시 사용자 원문이며 현재 지시나 일반 기술의 검증 근거가 아니다. image에는 이번 예시에서 사용한 실제 파일 {proofs[5]['photo_count']}장·{proofs[6]['photo_count']}장이 있다. 과거 원본 후보 전체가 동봉된 것은 아니다. 이전 고객의 사연·제품·범위를 새 작업에 옮기지 않는다. 선택 이유는 각 사례의 사진선택_보완메모.md와 초안의 ④에 있다.

게시용본문.txt·작성자료.json·이미지포함.html·PDF는 동일한 ③ 본문을 사용한다. PDF는 5번 {proofs[5]['pages']}쪽, 6번 {proofs[6]['pages']}쪽 전부 실제 렌더를 열어 검토했다. 출력검증.json은 이번 제작 때 수행한 기록이며 새 채팅이 직접 검사했다는 뜻이 아니다. 쪽수·사진 수는 다른 글의 목표가 아니다.

기술자료의 관리 지식은 보존하되 상담·관리 주제를 요청할 때 활용한다. 일반 시공 후기에 자동 삽입하지 않는다. 기술·차종 출처는 본문 밖 편집 메모와 상위 기술자료에 있다. 실제 새 채팅에 업로드해 다시 작성하는 시험과 외부 게시·문의 발송은 하지 않았다.
'''
for root in [b,p]:
 target=root/'전문성_작성예시'
 assert (backup/root.name/'전문성_작성예시').is_dir()
 for c in [5,6]:
  dest=target/str(c)
  if dest.exists():shutil.rmtree(dest)
  shutil.copytree(r/'output'/str(c),dest)
  shutil.copy2(r/str(c)/'사진선택_보완메모.md',dest/'사진선택_보완메모.md')
  shutil.copy2(r/str(c)/'시공자관점_보완메모.md',dest/'시공자관점_보완메모.md')
 if (target/'pdf').exists():shutil.rmtree(target/'pdf')
 shutil.copytree(r/'output/pdf',target/'pdf')
 (target/'README.md').write_text(notes)
# Future examples can choose a different photo count; compare the actual canonical lists and proof.
f=p/'검토/validate_package.py';s=f.read_text()
s=s.replace('for case,total in [(5,8),(6,23)]:','for case in [5,6]:')
s=s.replace("names=[b['filename'] for b in blocks if b['type']=='image']\n if names", "names=[b['filename'] for b in blocks if b['type']=='image']\n total=len(names)\n if total==0 or len(set(names))!=total:errors.append([case,'empty or repeated example photos'])\n if names")
f.write_text(s)
print(json.dumps({str(c):{'photos':x['photo_count'],'pages':x['pages']} for c,x in proofs.items()},ensure_ascii=False))
