from pathlib import Path
import re,json,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'사진역할별_문체보완_2026-12-04';prev=b/'사진배치_보완_2026-12-04'
repls={
'FIRST_MESSAGE.txt':[('사진 속 손·도구·필름 위치만 설명하지 말고,','해당 부위의 실제 필름 시공 사진 구간에서는 손·도구·필름 위치만 설명하지 말고,')],
'START_HERE.md':[('제공된 고객 이야기와 관련 기술·선택 기준으로 중요한 장면을 설명한다.','제공된 고객 이야기와 차량·완성 외관의 분위기를 살린다. 해당 부위의 실제 필름 시공 사진 구간에서만 기술·선택·마감 판단을 연결한다.')],
'01_문체와구성_가이드.md':[('이번 부위·요청 → 중요한 기술·선택 판단과 이유 → 관련 결과·고객의 궁금증으로 문장을 연결한다.','실제 필름 시공 사진 구간에서 이번 부위·요청 → 신경 쓰는 기술·적용 판단과 이유 → 확인된 작업으로 문장을 연결한다.')],
'03_시공구분과_사실검증.md':[('- K는 사진에 보이지 않는 원리·판단 기준을 설명할 수 있는 근거다. 사진에 없다는 이유만으로 유용한 전문 설명을 모두 삭제하지 않는다. 대신 그 원리를 이번 작업의 수행 사실로 바꾸지 않는다.','- K는 사진에서 직접 보이지 않는 원리의 기술 근거다. 해당 부위의 실제 필름 시공 사진이 있는 본문 구간에서 이 지식으로 판단을 설명할 수 있다. 작업 사진이 없으면 시공자 관점 문단으로 자동 삽입하지 않고 본문 밖 참고로 보존한다. 일반 원리를 이번 작업의 수행 사실로 바꾸지 않는다.'),('사용자 설명으로 확인된 과정은 사진 유무와 구분해서 쓸 수 있다.','사용자 설명으로 확인된 과정은 사진 유무와 구분해서 쓸 수 있다. 다만 사실 인정과 시공자 판단 문단의 배치 조건은 별개다. 시공자가 신경 쓰는 설명을 적용할 실제 작업 사진 구간이 있는지는 12에 따라 판단한다.')],
'07_최종검토_체크리스트.md':[('사진에서 읽을 수 없는 전문 지식도 신뢰할 근거가 있으면 적절히 활용했는가. 사실 검증을 이유로 모든 전문 설명을 삭제하지 않았는가.','원리 자체가 사진에 직접 보이지 않아도 공식 근거로 설명할 수 있음을 이해했는가. 그 원리를 시공자 판단으로 쓰는 본문 위치는 해당 부위의 실제 필름 시공 사진 구간으로 한정했는가.')],
'13_필름기술_핵심참조.md':[('본문에 모든 지식을 나열하지 않는다. 이번 작업과 관련된 고객의 궁금증을 고르고 그 이유를 사진 가까이 설명한다.','본문에 모든 지식을 나열하지 않는다. 시공자의 집중 지점·판단을 설명하는 기술 문단은 해당 부위의 실제 필름 시공 사진 구간에서만 사용한다. 전경·완성 사진만 있는 곳은 기존의 차량 매력·범위·질감·결과 설명을 유지한다.')]
}
for name,items in repls.items():
 s=(b/name).read_text()
 for a,z in items:assert a in s,(name,a);s=s.replace(a,z)
 for root in [b,p,r/'개정가이드']:(root/name).write_text(s)
name='12_전문설명과차량도입_가이드.md';s=(b/name).read_text();a='사진을 먼저 실제로 보고 역할을 정한다.';z='고객과 함께 색상·질감을 선택한 실제 사연은 도입이나 전경 구간에서 자연스럽게 소개할 수 있다. 이는 부위별 필름 공법·마감 판단 설명과 구분한다.\n\n'+a;assert a in s;s=s.replace(a,z)
for root in [b,p,r/'개정가이드']:(root/name).write_text(s)
for c in [5,6]:
 s=Path(f'/private/tmp/lucid_case{c}_scoped_revision.md').read_text()
 if c==5:
  a='이런 부분 재시공은 작업한 곳이\n기존 외관과 자연스럽게 어우러지는 모습까지\n함께 생각하게 됩니다.\nS580이 가진 정갈한 인상을 이어가는 것이죠.\n\n';assert a in s;s=s.replace(a,'')
 (r/str(c)/f'case{c}_개선초안.md').write_text(s)
 (r/str(c)/'사진역할별_수정메모.md').write_text(Path(f'/private/tmp/lucid_case{c}_scoped_notes.md').read_text())
 body=s.split('[본문 시작]',1)[1].split('[본문 끝]',1)[0]
 names=re.findall(r'\[사진: (.*?)\]',body)
 table=s.split('## ④',1)[1].split('## ⑤',1)[0].split('### 미선택',1)[0]
 assert names==re.findall(r'KakaoTalk_Image_[^\s`|]+\.jpeg',table)
 assert len(names)=={5:11,6:27}[c]
 assert not any(x in body for x in ['첫 세차','고압수','광택용 연마제'])
 print('case',c,'photo order/table passed',len(names))
(r/'검증/가이드수정목록.json').write_text(json.dumps(sorted(f.name for f in (r/'개정가이드').iterdir()),ensure_ascii=False,indent=2))
# Reuse archive verification code, with this revision's scope and preserved prior archive.
s=(prev/'lucid_finalize_photo_revision.py').read_text()
s=s.replace('사진배치_보완_2026-12-04','사진역할별_문체보완_2026-12-04').replace('2026-12-04_관리멘트사진배치수정전','2026-12-04_사진역할별문체수정전').replace('사진배치_패키지검사','사진역할별_패키지검사').replace('.목줄_test.photo.build.zip','.목줄_test.scoped.build.zip').replace('관리 멘트·사진 배치 개정 후','사진 역할별 문체 개정 후').replace('# 관리 멘트·사진 배치 보완 후 최신 검토','# 사진 역할별 문체 보완 후 최신 검토')
a='추가 요청에 따라 차량 감상 위주의 설명을 줄이고 ‘차량·부위 특징 → 매장이 중요하게 보는 판단 → 확인된 실제 작업 → 사진·결과’로 이어지도록 두 원고와 가이드를 다시 정리했다. 차량에 대한 애정, 사실 검증과 시공 구분 원칙은 유지했다.'
z='최신 요청에 따라 시공자가 신경 쓰는 설명은 해당 부위의 실제 필름 부착·성형·마감 사진 구간에만 남겼다. 나머지 차량 전경·완성·정적인 디테일·도입·마무리는 이전의 차량 애정, 고객 이야기, 질감과 분위기, 결과와 상담 흐름으로 복원했다. 일반 기술의 근거와 본문에 배치할 사진 조건을 구분했고 사실 검증·시공 구분은 유지했다.'
assert a in s;s=s.replace(a,z);(r/'finalize_package.py').write_text(s)
