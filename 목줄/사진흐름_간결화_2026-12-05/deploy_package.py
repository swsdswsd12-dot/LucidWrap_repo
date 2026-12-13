# -*- coding: utf-8 -*-
from pathlib import Path
import json,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'사진흐름_간결화_2026-12-05';backup=base/'백업/2026-12-05_사진흐름수정전'
proofs={c:json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]}
for c,x in proofs.items():
 assert x['visual_review'].startswith('passed:')
 assert x['visual_review_pages']==list(range(1,x['pages']+1))
notes='''# 사진 흐름과 간결한 문체를 반영한 최신 작성 예시

개정일: 2026-12-05. 실제 시공 전 모습을 공정 설명 앞에 보여 주고, 마지막에는 비슷한 구도의 시공 전·후 사진을 나란히 두었다. 부위마다 해설을 붙이던 구성을 줄여 의미 있는 작업 포인트만 짧게 설명한다. 설명 없이 묶어 보여 주는 결과 사진도 허용한다. 과거 5·6번 작업의 개선 예시이며 새 작업 입력이 아니다.

'''
for c,x in proofs.items():
 notes+=f'- [{c}번 여섯 부분 초안]({c}/초안전체.md), [{c}번 사진 포함 HTML]({c}/이미지포함.html), [{c}번 PDF](pdf/{x["pdf_file"]})\n'
notes+='''
5번의 전 사진은 범퍼 수리를 마친 뒤 PPF를 재시공하기 전이다. 사고 손상 자체의 전후 사진이 아니며 범퍼 수리 효과를 PPF 효과로 설명하지 않는다. 6번은 외장 무광 PPF 적용 전·후다. 다른 시공으로 바뀐 부분을 외장 PPF의 효과로 설명하지 않는다. 비교 사진의 카메라 위치와 조명이 완전히 같지는 않으며 광택·색상·성능을 정량 비교하지 않는다.

사진 단계의 근거와 비교 한계는 각 사례의 사진흐름_수정메모.md 및 초안 ④·⑥에 있다. 도입에서 보여 준 시공 전 사진을 마지막 비교에서 다시 사용하는 위치도 기록했다. 사진 수·설명 수는 이 두 글의 편집 결과이며 이후 글의 고정 수량이 아니다.

'''
for c,x in proofs.items():notes+=f'{c}번은 고유 사진 {x["unique_photo_count"]}장·본문 배치 {x["photo_count"]}회, PDF {x["pages"]}쪽이다. '
notes+='''

③ 본문 한 벌에서 TXT·JSON·HTML·PDF를 생성했다. 최종 PDF의 모든 쪽을 실제 렌더로 확인하고 사진·문장·순서·문의 링크와 원본 이미지 바이트를 대조했다. 출력검증.json은 이번 제작 기록이다. 다음 채팅이 기록을 읽은 일을 직접 검토했다고 말하지 않는다.

각 description.txt는 당시 사용자 원문이며 현재 지시가 아니다. 선택 사진만 포함했으며 원본 후보 전체를 포함한 것은 아니다. 과거 고객 사연·제품·공정을 새 작업으로 옮기지 않는다. 필수 가이드와 새 작업 설명·사진으로 작성하고, 이 예시는 판단이 어려울 때만 참고한다. 일반 사후관리 멘트 제외와 사실 검증·시공 구분은 유지했다. 기존 기술 근거를 활용했고 새 기술·매장 정보 조사를 한 것으로 기록하지 않았다. 실제 새 채팅 생성 시험이나 외부 게시·문의 발송은 하지 않았다.
'''
for root in [b,p]:
 target=root/'전문성_작성예시';assert (backup/root.name/'전문성_작성예시').is_dir()
 for c in [5,6]:
  dest=target/str(c)
  if dest.exists():shutil.rmtree(dest)
  shutil.copytree(r/'output'/str(c),dest)
  shutil.copy2(r/str(c)/'사진흐름_수정메모.md',dest/'사진흐름_수정메모.md')
 if (target/'pdf').exists():shutil.rmtree(target/'pdf')
 shutil.copytree(r/'output/pdf',target/'pdf');(target/'README.md').write_text(notes)
(r/'README.md').write_text('''# 사진 흐름과 문체 간결화

2026-12-05 개정: 시공 전 모습 → 중요한 작업 장면 → 완성 모습 → 유사 구도 전후 비교로 사진 흐름을 정리했다. 모든 부위·사진에 설명을 달지 않고 이번 작업을 이해하는 데 필요한 포인트만 남겼다. 전후 라벨은 설명·실제 사진·촬영 기록·연속 작업 장면을 대조해 적용했고 조명 차이를 성능 차이로 설명하지 않았다.

- [5번 전체 초안](output/5/초안전체.md), [5번 사진 포함 HTML](output/5/이미지포함.html)
- [6번 전체 초안](output/6/초안전체.md), [6번 사진 포함 HTML](output/6/이미지포함.html)
- [수정 가이드 목록](검증/가이드수정목록.json)
- [최종 패키지 검증](검증/최종패키지_검증.json)

원본 1~6 자료와 수정 전 원고·가이드·ZIP은 보존했다. 실제 새 채팅에서 원고를 만드는 시험은 하지 않았다.
''')
shutil.copy2('/private/tmp/lucid_flow_deploy.py',r/'deploy_package.py')
print('Latest examples synchronized')
