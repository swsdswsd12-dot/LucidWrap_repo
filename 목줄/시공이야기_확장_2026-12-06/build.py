from pathlib import Path
import re,json,shutil
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';R=B/'시공이야기_확장_2026-12-06';old=B/'전문성_작성예시'
previous=json.loads((R/'검증/수정전_본문지표.json').read_text());metrics={}
for c in [5,6]:
 draft=Path(f'/private/tmp/lucid_case{c}_narrative.txt').read_text().strip()
 names=re.findall(r'^\[사진:\s*(.*?)\]$',draft,re.M)
 assert names==previous[str(c)]['photo_order'],(c,'photo order differs')
 original=(old/str(c)/'초안전체.md').read_text()
 current=original.split('[본문 시작]',1)[1].split('[본문 끝]',1)[0].strip()
 assert draft.splitlines()[0]==current.splitlines()[0],(c,'title changed; reconcile candidates')
 assert re.findall(r'^\[[^]]+\]\(https?://[^)]+\)$',draft,re.M)==re.findall(r'^\[[^]]+\]\(https?://[^)]+\)$',current,re.M)
 full=original.replace(current,draft)
 full=full.replace(f'# {c}번 공정 흐름 보완 초안',f'# {c}번 시공 이야기 보완 초안')
 full=full.replace('투명 PPF의 마지막 전후 비교를 제외하고 실제 준비·부위별 적용·마감 사진의 흐름을 복원했다.','사진·공정 흐름을 유지하고 장면 표지에 머문 본문을 시공자의 작업 이야기로 충분히 풀었다. 투명 PPF의 마지막 비교는 제외한다.')
 full=full.replace('투명 PPF의 마지막 비교를 제외하고 실제 준비·부위별 적용·마감 사진의 흐름을 복원했다.','사진·공정 흐름을 유지하고 장면 표지에 머문 본문을 시공자의 작업 이야기로 충분히 풀었다. 투명 PPF의 마지막 비교는 제외한다.')
 full+='\n\n## 이번 본문 보완 메모 — 게시용 본문 밖\n\n[이전 담당자 글과의 비교·수정 기록](문체보완_비교메모.md)을 참고한다. 과거 원문에만 있는 사실을 채택하지 않고, 실제 설명과 사진에서 확인한 작업의 맥락·부위별 관심·진행을 보충했다. 사진의 선택·등장 순서는 직전 개정과 같고, 분량이나 증가 배수를 다음 글의 목표로 정하지 않는다.\n'
 (R/str(c)/f'case{c}_개선초안.md').write_text(full)
 note=Path(f'/private/tmp/lucid_case{c}_narrative_notes.md').read_text()
 # Local producer paths are not needed to understand a portable reference note.
 note=re.sub(r'/Users/melonjul/Desktop/LucidWrap/목줄/블로그재검토_2026-12-06/posts/(\d+)/본문.txt',r'https://blog.naver.com/lucidwrap/\1',note)
 note=re.sub(r'/Users/melonjul/Desktop/LucidWrap/[^\s`)]+','이 사례의 원본·사진 자료',note)
 note=re.sub(r'/private/tmp/[^\s`)]+','이 사례의 본문 초안',note)
 (R/str(c)/'문체보완_비교메모.md').write_text(note)
 prose=re.sub(r'^\[사진:.*?\]\s*$','',draft,flags=re.M);prose=re.sub(r'^\[[^]]+\]\(https?://[^)]+\)\s*$','',prose,flags=re.M);prose='\n'.join(prose.splitlines()[1:])
 count=len(re.sub(r'\s+','',prose));before=previous[str(c)]['body_characters_without_whitespace_photo_markers_title_and_link']
 metrics[str(c)]={'before_characters':before,'after_characters':count,'ratio':round(count/before,2),'count_basis':'제목·사진 자리표시·문의 링크·공백 제외 본문','photo_count':len(names),'unique_photo_count':len(set(names)),'photo_order_unchanged':True}
(R/'검증/본문보완_비교지표.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2))
print(json.dumps(metrics,ensure_ascii=False))
