from pathlib import Path
import shutil,json,re,hashlib
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';P=BASE/'목줄_test';R=B/'시공이야기_확장_2026-12-06';BACK=BASE/'백업/2026-12-06_시공이야기수정전'
assert not BACK.exists(),'Backup already exists; inspect before rerunning'
BACK.mkdir(parents=True)
for root in [B,P]:
 d=BACK/root.name;d.mkdir()
 for f in root.iterdir():
  if f.is_file() and f.suffix in ['.md','.txt']:shutil.copy2(f,d/f.name)
 shutil.copytree(root/'전문성_작성예시',d/'전문성_작성예시')
 if (root/'검토').exists():shutil.copytree(root/'검토',d/'검토')
shutil.copy2(BASE/'목줄_test.zip',BACK/'목줄_test_수정전.zip')
for d in ['5','6','output','검증','개정가이드']: (R/d).mkdir(parents=True,exist_ok=True)
old=B/'블로그재검토_2026-12-06'
s=(old/'export_cases.py').read_text().replace('PPF재시공_공정흐름보완','PPF재시공_시공이야기보완').replace('무광PPF_공정흐름보완','무광PPF_시공이야기보완')
(R/'export_cases.py').write_text(s)
metrics={}
for c in [5,6]:
 d=B/'전문성_작성예시'/str(c)
 body=(d/'게시용본문.txt').read_text().strip();prose=re.sub(r'^\[사진:.*?\]\s*$','',body,flags=re.M);prose=re.sub(r'^\[[^]]+\]\(https?://[^)]+\)\s*$','',prose,flags=re.M);prose='\n'.join(prose.splitlines()[1:])
 metrics[str(c)]={'body_characters_without_whitespace_photo_markers_title_and_link':len(re.sub(r'\s+','',prose)),'photo_order':json.loads((d/'작성자료.json').read_text())['photo_order']}
 shutil.copy2(d/'사진흐름_수정메모.md',R/str(c)/'사진흐름_수정메모.md')
 if (d/'단계근거').exists():shutil.copytree(d/'단계근거',R/str(c)/'단계근거')
(R/'검증/수정전_본문지표.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2))
# Prepare a small durable clarification, keeping all earlier fact and construction rules.
extra='''

## 시공자의 이야기를 충분히 풀어 쓰는 호흡

쉬운 말투와 짧은 시각적 줄을 본문 전체의 짧은 요약으로 해석하지 않는다. 사진 묶음마다 ‘작업 모습입니다·이어서 보여드립니다’만 붙이면 공정은 보여도 실제로 차를 맡아 작업하는 사람의 이야기가 빠진다. 이번 요청에서 왜 이 작업을 맡았는지, 지금 부위에서 무엇을 살리고 싶은지, 작업이 진행되며 전체 모습이 어떻게 이어지는지를 자료에 맞게 풀어 준다.

사진에 있는 행위와 부위의 특징을 바탕으로 매장의 관점을 자연스럽게 말한다. 모든 부위를 ‘중요합니다·신경 씁니다·하고 싶었습니다’로 닫거나 같은 원리를 이름만 바꿔 반복하지 않는다. 설명이 필요한 묶음에는 여러 문단을 쓸 수 있고, 결과 사진은 여유 있게 짧은 감상으로 넘겨도 된다. 각 구간의 길이를 똑같이 맞추지 않는다.

분량은 실제 사연·선택 이유·부위별 작업 흐름·관심 지점·확인된 결과를 충분히 전달한 뒤 결정한다. 과거 글과 같은 글자 수를 채우거나 이 예시의 증가 배수를 다음 글의 기준으로 삼지 않는다. 내용을 늘리기 위해 원문에만 있는 고객 발언·보험 처리·특정 약제·공법·검수·성능을 채택하지 않는다. 일반 기술 강의와 관리 안내도 자동으로 덧붙이지 않는다.
'''
for name in ['01_문체와구성_가이드.md','12_전문설명과차량도입_가이드.md']:
 s=(B/name).read_text()+extra;(R/'개정가이드'/name).write_text(s)
line='짧은 줄바꿈을 짧은 전체 원고로 해석하지 않는다. 장면 이름만 붙이고 넘어가지 말고, 확인된 입고·선택 이야기와 부위별 작업의 관심·진행을 시공자의 말투로 충분히 풀어 준다. 분량을 늘리려고 고객·공법·성과를 만들거나 같은 교훈을 반복하지 않는다.'
for name in ['AGENTS.md','START_HERE.md','FIRST_MESSAGE.txt','06_초안출력_형식.md','11_본문작성과파일출력_기준.md']:
 s=(B/name).read_text()+'\n\n'+('## 2026-12-06 본문 호흡 보완\n\n' if name.endswith('.md') else '')+line+'\n';(R/'개정가이드'/name).write_text(s)
name='07_최종검토_체크리스트.md';s=(B/name).read_text()+'\n\n## 이야기의 충분성\n\n- [ ] 장면 이름·사진 캡션만 이어져 실제 작업의 맥락이 빠지지 않았는가.\n- [ ] 입고·선택 이유와 부위별 작업의 관심·진행을 충분히 풀면서 같은 교훈은 반복하지 않았는가.\n- [ ] 길이를 늘리기 위해 원문에만 있는 고객 반응·보험 처리·공법·검수를 채택하지 않았는가.\n- [ ] 모든 사진 묶음의 문단 길이를 똑같이 맞추지 않았는가. 분량·증가 배수를 고정 공식으로 만들지 않았는가.\n';(R/'개정가이드'/name).write_text(s)
name='10_가이드변경_결정표.md';s=(B/name).read_text()+'''\n\n## 같은 날 5·6번 본문 호흡 보완\n\n공정 사진을 복원한 뒤에도 본문이 장면 표지와 짧은 요약에 머문다는 피드백을 반영했다. 이전 담당자 두 글의 전체 본문과 실제 작업 원본을 다시 대조하고, 확인된 사연에서 부위별 작업으로 이어지는 맥락과 시공자의 관심을 충분히 풀어 쓰도록 수정했다. 새로 전체 블로그를 다시 수집한 작업은 아니며, 앞선 200개 재검토 기록은 그대로 보존한다.\n\n사진의 단계와 순서는 유지한다. 투명 PPF의 마지막 비교 제외, 무광 PPF의 확인된 선택 비교, 사실 검증과 시공 구분은 바꾸지 않는다. 이전 글과 같은 글자 수나 일정 증가 배수를 새 기준으로 삼지 않는다. 최신 적용 예시는 전문성_작성예시의 본문·PDF이며 과거 사례를 매번 읽을 의무는 없다.\n''';(R/'개정가이드'/name).write_text(s)
print(json.dumps({'revision':str(R),'backup':str(BACK),'before':metrics},ensure_ascii=False))
