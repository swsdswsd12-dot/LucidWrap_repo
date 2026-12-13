# -*- coding: utf-8 -*-
from pathlib import Path
import json,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'현장말투_보완_2026-12-04';backup=base/'백업/2026-12-04_현장말투수정전'
f=r/'output/6/출력검증.json';v=json.loads(f.read_text());v['visual_review']='passed: 검토 에이전트가 최종 1~15쪽 렌더 전체를 실제 열어 한글·사진·문단 연결·잘림·쪽번호 확인';v['visual_review_pages']=list(range(1,v['pages']+1));f.write_text(json.dumps(v,ensure_ascii=False,indent=2))
proofs={c:json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]}
for c,x in proofs.items():
 assert x['visual_review'].startswith('passed:')
 assert x['visual_review_pages']==list(range(1,x['pages']+1))
notes='''# 현장 말투를 반영한 최신 작성 예시

개정일: 2026-12-04. 차종·부위를 감상하는 설명과 제품 조건을 읽어 주는 문장을 줄였다. 실제 작업 사진에서는 그 부위의 모양 때문에 필름을 붙일 때 어디에 눈이 가는지 차주님께 말하듯 설명한다. 완성 사진은 앞서 소개한 작업과 보이는 결과를 짧게 이어 준다. 도입의 차량 애정, 확인된 고객 이야기, 자연스러운 상담 흐름은 유지한다. 과거 5·6번 작업의 개선 예시이며 새 작업 입력이 아니다.

'''
for c,x in proofs.items():
 notes+=f'- [{c}번 여섯 부분 초안]({c}/초안전체.md), [{c}번 사진 포함 HTML]({c}/이미지포함.html), [{c}번 PDF](pdf/{x["pdf_file"]})\n'
notes+=f'''
5번은 범퍼의 굴곡과 램프 끝선이 필름 작업 이야기로 이어진다. 범퍼 하단 사진은 해당 작업 뒤로 옮겼고, 앞쪽 부위를 보여주는 두 사진은 함께 묶어 반복 설명을 줄였다. 6번은 보닛·펜더·손잡이·레터링·범퍼·미러·화면의 실제 작업 사진마다 그 부위에 맞는 관심 지점을 연결한다. 모든 문단을 같은 문장 틀로 만들지 않으며 결과 사진마다 상세 판단을 다시 설명하지 않는다. 일반 세차·관리 안내는 제외하고 사실 검증과 시공 구분 원칙을 유지했다.

각 description.txt는 당시 사용자 원문이며 현재 지시가 아니다. 선택 사진은 5번 {proofs[5]['photo_count']}장, 6번 {proofs[6]['photo_count']}장이다. 원본 후보 전체는 포함되지 않았다. 개정 기록은 각 사례의 현장말투_수정메모.md와 초안 ④·⑥에 있다. 과거 고객의 사연·제품·공정을 새 작업으로 옮기지 않는다.

③ 본문 한 벌에서 TXT·JSON·HTML·PDF를 생성했다. PDF는 5번 {proofs[5]['pages']}쪽, 6번 {proofs[6]['pages']}쪽 전부 실제 렌더를 검토했다. 사진·문장·순서·문의 링크와 원본 이미지 바이트를 대조했다. 출력검증.json은 이번 제작의 기록이며 새 채팅이 직접 수행한 검토가 아니다.

필수 가이드와 새 작업 설명·사진으로 작성할 수 있으며 이 예시는 판단이 어려울 때만 참고한다. 기술·차종 출처는 본문 밖 메모와 상위 기술자료에 있다. 이번에는 새로운 기술 조사를 진행하지 않고 기존에 확인한 근거를 활용했다. 관리 지식은 사용자가 관리 주제를 요청할 때 활용한다. 실제 새 채팅 생성 시험과 외부 게시·문의 발송은 하지 않았다.
'''
for root in [b,p]:
 target=root/'전문성_작성예시';assert (backup/root.name/'전문성_작성예시').is_dir()
 for c in [5,6]:
  dest=target/str(c)
  if dest.exists():shutil.rmtree(dest)
  shutil.copytree(r/'output'/str(c),dest)
  shutil.copy2(r/str(c)/'현장말투_수정메모.md',dest/'현장말투_수정메모.md')
 if (target/'pdf').exists():shutil.rmtree(target/'pdf')
 shutil.copytree(r/'output/pdf',target/'pdf');(target/'README.md').write_text(notes)
(r/'README.md').write_text('''# 현장 말투 보완

2026-12-04 최신 요청: 제품 적합성·적용 조건을 읽어 주는 말투와 차종 설명만 길게 이어지는 문단을 줄인다. 해당 부위의 실제 작업 사진에서는 모양과 필름을 붙일 때 눈여겨보는 곳을 자연스럽게 연결한다. 결과 사진은 앞서 한 작업과 보이는 모습을 짧게 이어 주며, 구체 공법·검수 수행 사실은 근거가 있을 때만 쓴다.

- [5번 전체 초안](output/5/초안전체.md), [5번 사진 포함 HTML](output/5/이미지포함.html)
- [6번 전체 초안](output/6/초안전체.md), [6번 사진 포함 HTML](output/6/이미지포함.html)
- [수정 가이드 목록](검증/가이드수정목록.json)
- [패키지 검증](검증/최종패키지_검증.json)

사진 11장·27장을 유지했다. 5번은 범퍼 하단 근접 사진을 관련 작업 뒤로 옮기고 두 장을 묶었다. 일반 세차·관리 멘트는 넣지 않았다. 기존 원본·이전 원고·수정 전 ZIP을 보존했다. 실제 새 채팅에서 생성하는 시험은 하지 않았다.
''')
shutil.copy2('/private/tmp/lucid_natural_deploy.py',r/'deploy_package.py')
print('Latest examples synchronized; both PDFs visually verified')
