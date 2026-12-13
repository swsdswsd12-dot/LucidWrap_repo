# -*- coding: utf-8 -*-
from pathlib import Path
import re,json,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');r=base/'목줄/사진흐름_간결화_2026-12-05'
for c in [5,6]:
 s=Path(f'/private/tmp/lucid_case{c}_photo_flow.md').read_text()
 s=s.replace('(lucid_case5_photo_flow_notes.md)','(사진흐름_수정메모.md)')
 if c==5:
  s=s.replace('입고 당시 다른 각도에서 본 앞모습입니다.','다른 각도에서 본 재시공 전 모습입니다.')
  s=s.replace('처음 입고했을 때와 재시공 후의 앞모습도','PPF 재시공 전과 후의 앞모습도')
  s=s.replace('바깥쪽으로 가늘어지는 램프의 모양을 따라\n필름 끝선도 단정하게 이어지는 마무리를 생각합니다.','바깥쪽으로 가늘게 빠진 램프라\n끝부분의 마무리에도 눈이 갑니다.')
  s=s.replace('새 PDF 생성·페이지 시각 검수는 아직 하지 않았다.','이 문단은 원고 편집 단계의 기록이다. 최종 파일 생성·페이지 시각 검토 결과는 `출력검증.json`에 기록한다.')
 body=s.split('[본문 시작]',1)[1].split('[본문 끝]',1)[0]
 names=re.findall(r'\[사진:\s*(.*?)\]',body)
 table=s.split('## ④',1)[1].split('## ⑤',1)[0]
 tabnames=re.findall(r'\|\s*`?(KakaoTalk_Image_[^|`\s]+\.jpeg)`?\s*\|',table)
 assert names==tabnames,(c,names,tabnames)
 assert all((base/str(c)/'image'/n).is_file() for n in names)
 (r/str(c)/f'case{c}_개선초안.md').write_text(s)
 note=Path(f'/private/tmp/lucid_case{c}_photo_flow_notes.md').read_text()
 # Portable provenance points at the included corpus, not the original production folder.
 note=note.replace('`전수분석_2026-12-04/posts/224400937809/`의 `본문.txt`, `record.json`, `sheet_01.jpg`, `images/`','패키지의 [해당 게시물 본문](../../추가분석근거/게시물/224400937809/본문.txt)과 [사진·확인 기록](../../추가분석근거/게시물/224400937809/구조와확인기록.json)으로 확인할 수 있다. 제작 당시에는 원 게시 이미지와 별도 수집 기록도 대조했으며, 패키지는 연락판과 그 확인 기록을 보존한다')
 (r/str(c)/'사진흐름_수정메모.md').write_text(note)
 print(c,'photo placements',len(names),'unique',len(set(names)))
shutil.copy2('/private/tmp/lucid_install_flow_cases.py',r/'install_cases.py')
