from pathlib import Path
import json,re,shutil
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';P=BASE/'목줄_test';R=B/'문단사진_보완_2026-12-06';BACK=BASE/'백업/2026-12-06_문단사진수정전'
assert not BACK.exists()
BACK.mkdir(parents=True)
for root in [B,P]:
 dest=BACK/root.name;dest.mkdir()
 for f in root.iterdir():
  if f.is_file() and f.suffix in ['.md','.txt']:shutil.copy2(f,dest/f.name)
 shutil.copytree(root/'전문성_작성예시',dest/'전문성_작성예시')
 if (root/'검토').exists():shutil.copytree(root/'검토',dest/'검토')
shutil.copy2(BASE/'목줄_test.zip',BACK/'목줄_test_수정전.zip')
for d in ['5','6','output','검증','개정가이드']:(R/d).mkdir(parents=True,exist_ok=True)
old=B/'시공이야기_확장_2026-12-06'
s=(old/'export_cases.py').read_text().replace('_시공이야기보완','_문단사진보완');(R/'export_cases.py').write_text(s)
for c in [5,6]:
 d=B/'전문성_작성예시'/str(c)
 for name in ['사진흐름_수정메모.md','문체보완_비교메모.md']:shutil.copy2(d/name,R/str(c)/name)
 if (d/'단계근거').exists():shutil.copytree(d/'단계근거',R/str(c)/'단계근거')
addition='''

## 2026-12-06 후속: 충분한 본문 사이에 사진 넣기

시공자의 이야기를 충분히 유지하면서, 설명 문단이 길게 이어지는 곳에는 그 내용에 맞는 실제 사진을 사이에 넣는다. 사진을 앞에 여러 장 모으고 설명만 한참 이어 쓰는 방식을 피한다. 기존 묶음을 나누거나 원본에서 다른 각도·해당 작업 단계를 보여 주는 사진을 더 고른다. 새로 고른 사진도 실제로 확인한다.

내용은 줄이지 않아도 된다. 작업을 설명하다 관심 부위나 이야기의 초점이 바뀌는 지점에서 문단을 나누고 사진으로 이어 준다. 사진을 추가했다는 이유로 손·도구의 동작을 다시 설명하는 캡션을 덧붙이지 않는다. 같은 부위라도 전체 작업 모습과 근접 장면처럼 서로 다른 역할이 있어야 한다.

사진은 바로 앞뒤의 설명과 단계가 맞아야 한다. 시공 중 설명 사이에 완료 사진을 넣어 실제 작업 장면처럼 보이게 하지 않는다. 확인된 전후 비교 한 쌍과 비교 설명은 함께 유지하고, 투명 PPF는 마지막 전후 비교를 만들지 않는다. 모든 문단에 사진을 강제하거나 사진 수·간격을 검색 노출 공식으로 고정하지 않는다.
'''
for name in ['01_문체와구성_가이드.md','09_사진선택과배치_가이드.md','11_본문작성과파일출력_기준.md']:(R/'개정가이드'/name).write_text((B/name).read_text()+addition)
short='충분한 작업 이야기는 유지하되 긴 설명 사이에 그 문단의 부위·단계에 맞는 실제 사진을 나누어 배치한다. 앞에 몰린 사진 묶음을 나누거나 실제 확인한 다른 각도·과정 사진을 더 고른다. 사진 수를 늘리려고 반복 사진·사진 동작 해설을 추가하지 않는다. 확인된 전후 비교 쌍은 함께 두고 투명 PPF의 마지막 비교는 제외한다.'
for name in ['AGENTS.md','START_HERE.md','FIRST_MESSAGE.txt','06_초안출력_형식.md']:(R/'개정가이드'/name).write_text((B/name).read_text()+'\n\n'+('## 문단 사이 사진 배치\n\n' if name.endswith('.md') else '')+short+'\n')
name='07_최종검토_체크리스트.md';(R/'개정가이드'/name).write_text((B/name).read_text()+'''\n\n## 문단과 사진의 호흡\n\n- [ ] 충분한 작업 이야기를 유지하면서 긴 설명 구간에 해당 부위·단계의 사진을 나누어 넣었는가.\n- [ ] 추가한 사진을 실제로 확인했으며, 다른 각도·공정·디테일 등 역할이 있는가.\n- [ ] 사진 앞뒤 설명과 시공 전·작업 중·완성의 상태가 맞는가.\n- [ ] 비교가 필요한 두 사진과 설명을 분리하지 않았는가. 투명 PPF의 마지막 비교는 제외했는가.\n- [ ] 사진을 추가한 뒤 TXT·본문·사진 목록·HTML·PDF의 순서를 함께 갱신했는가.\n''')
name='10_가이드변경_결정표.md';(R/'개정가이드'/name).write_text((B/name).read_text()+'''\n\n## 같은 날 문단 사이 사진 배치 보완\n\n설명을 충분히 늘린 뒤 문단 사이 사진이 부족하다는 사용자 피드백을 반영했다. 기존 본문을 줄이지 않고 사진 묶음을 문단 사이로 나누며, 실제 원본에서 해당 단계의 다른 장면을 추가한다. 직전의 ‘사진 순서 유지’는 그 수정의 작업 범위를 설명한 기록이며 앞으로 배치를 바꾸지 말라는 규칙이 아니다.\n\n가이드의 새 편집 기준은 사용자 선호에 따른 제안이다. 과거 200개 게시물의 관찰 빈도나 검색 노출 공식으로 주장하지 않는다. 기존 시공 단계·사실 검증·서비스 구분은 유지한다.\n''')
print(str(R))
