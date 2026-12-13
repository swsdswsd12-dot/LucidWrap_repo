# -*- coding: utf-8 -*-
from pathlib import Path
import json,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'사진역할별_문체보완_2026-12-04';backup=base/'백업/2026-12-04_사진역할별문체수정전'
proofs={c:json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]}
for c,x in proofs.items():
 assert x['visual_review'].startswith('passed:')
 assert x['visual_review_pages']==list(range(1,x['pages']+1))
notes='''# 사진 역할별 문체를 반영한 최신 작성 예시

개정일: 2026-12-04. 시공자가 어떤 부분을 신경 쓰는지에 대한 설명은 해당 부위의 실제 필름 시공 사진 구간에만 사용했다. 차량 도입·전경·완성·정적인 디테일·마무리는 기존의 차량 애정, 고객 이야기, 색감·질감·분위기와 결과, 자연스러운 상담 방향을 유지했다. 과거 실제 5·6번 작업의 개선 예시이며 새 작업 입력이 아니다.

'''
for c,x in proofs.items():
 notes+=f'- [{c}번 여섯 부분 초안]({c}/초안전체.md), [{c}번 사진 포함 HTML]({c}/이미지포함.html), [{c}번 PDF](pdf/{x["pdf_file"]})\n'
notes+=f'''
5번의 범퍼·헤드라이트 작업 사진과 6번의 부위별 필름 작업 사진에서는 특징과 시공 판단을 연결한다. 전경·완성 사진에서 같은 판단을 반복하지 않는다. 일반 세차·관리 안내 제외, 설명 사이의 사진 분산, 사실 검증과 시공 구분 원칙은 유지했다.

각 description.txt는 당시 사용자 원문이며 현재 지시가 아니다. 선택된 사진은 5번 {proofs[5]['photo_count']}장, 6번 {proofs[6]['photo_count']}장이고 원본 후보 전체는 포함되지 않았다. 역할별 적용 기록은 각 사례의 사진역할별_수정메모.md와 초안 ④에 있다. 과거 고객의 사연·제품·공정을 새 작업으로 옮기지 않는다.

③ 본문 한 벌에서 TXT·JSON·HTML·PDF를 생성했다. PDF는 5번 {proofs[5]['pages']}쪽, 6번 {proofs[6]['pages']}쪽 전부 실제 렌더를 검토했다. 사진·문장·순서·문의 링크와 원본 이미지 바이트를 대조했다. 출력검증.json은 이 제작 때의 기록이며 새 채팅이 직접 수행한 검토가 아니다.

필수 가이드와 새 작업 설명·사진으로 작성할 수 있으며 이 예시는 판단이 어려울 때만 참고한다. 기술·차종 출처는 본문 밖 메모와 상위 기술자료에 있다. 지식 자료의 관리법은 상담·관리 주제를 요청할 때 활용한다. 실제 새 채팅 생성 시험과 외부 게시·문의 발송은 하지 않았다.
'''
for root in [b,p]:
 target=root/'전문성_작성예시';assert (backup/root.name/'전문성_작성예시').is_dir()
 for c in [5,6]:
  dest=target/str(c)
  if dest.exists():shutil.rmtree(dest)
  shutil.copytree(r/'output'/str(c),dest)
  shutil.copy2(r/str(c)/'사진역할별_수정메모.md',dest/'사진역할별_수정메모.md')
 if (target/'pdf').exists():shutil.rmtree(target/'pdf')
 shutil.copytree(r/'output/pdf',target/'pdf');(target/'README.md').write_text(notes)
(r/'README.md').write_text('''# 사진 역할별 문체 보완

2026-12-04 최신 요청: 시공자가 신경 쓰는 설명은 해당 부위의 실제 필름 시공 사진 구간에서만 사용하고, 나머지는 이전의 차량 애정·고객 이야기·질감과 분위기·결과·상담 흐름으로 복원했다.

- [5번 전체 초안](output/5/초안전체.md), [5번 사진 포함 HTML](output/5/이미지포함.html)
- [6번 전체 초안](output/6/초안전체.md), [6번 사진 포함 HTML](output/6/이미지포함.html)
- [수정 가이드 목록](검증/가이드수정목록.json)
- [패키지 검증](검증/최종패키지_검증.json)

사진 11장·27장과 순서를 유지했다. 일반 세차·관리 멘트는 넣지 않았다. 기존 원본·이전 원고·수정 전 ZIP을 보존했다. 실제 새 채팅에서 생성하는 시험은 하지 않았다.
''')
print('Latest examples synchronized')
