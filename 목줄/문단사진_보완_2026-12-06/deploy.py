from pathlib import Path
import json,shutil
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';P=BASE/'목줄_test';R=B/'문단사진_보완_2026-12-06';BACK=BASE/'백업/2026-12-06_문단사진수정전'
proofs={c:json.loads((R/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]}
for c,x in proofs.items():assert x['visual_review'].startswith('passed:') and x['visual_review_pages']==list(range(1,x['pages']+1))
metrics=json.loads((R/'검증/문단사진_비교지표.json').read_text())
for root in [B,P]:
 for f in (R/'개정가이드').iterdir():shutil.copy2(f,root/f.name)
 target=root/'전문성_작성예시';assert (BACK/root.name/'전문성_작성예시').exists()
 for c in [5,6]:
  if (target/str(c)).exists():shutil.rmtree(target/str(c))
  shutil.copytree(R/'output'/str(c),target/str(c))
  for name in ['사진흐름_수정메모.md','문체보완_비교메모.md','문단사진_수정메모.md','문단사진_배치기록.json']:shutil.copy2(R/str(c)/name,target/str(c)/name)
  if c==6:
   selected=json.loads(Path('/private/tmp/lucid_case6_interleave_review.json').read_text())
   selected.pop('max_text_between_photos_no_whitespace_before',None);selected.pop('max_text_between_photos_no_whitespace_after',None)
   (target/str(c)/'추가사진_확인기록.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2))
  if (R/str(c)/'단계근거').exists():shutil.copytree(R/str(c)/'단계근거',target/str(c)/'단계근거',dirs_exist_ok=True)
 if (target/'pdf').exists():shutil.rmtree(target/'pdf')
 shutil.copytree(R/'output/pdf',target/'pdf')
 note='''# 문단 사이 사진을 보완한 최신 예시

개정일: 2026-12-06 후속 편집. 과거5·6번 작업의 예시이며 새 작업 입력이 아니다. 직전 본문 문장·순서를 보존하고, 긴 설명 사이에 해당 부위·단계의 실제 사진을 배치했다. 앞에 몰린 사진 묶음도 설명 사이로 나누었다.

'''
 for c,x in proofs.items():
  m=metrics[str(c)];note+=f'- [{c}번 여섯 부분 초안]({c}/초안전체.md) · [본문 TXT]({c}/게시용본문.txt) · [사진 포함 HTML]({c}/이미지포함.html) · [PDF](pdf/{x["pdf_file"]}) · [배치 메모]({c}/문단사진_수정메모.md). 사진 {m["before"]["photo_placements"]}→{m["after"]["photo_placements"]}회, 현재 고유{x["unique_photo_count"]}장, PDF{x["pages"]}쪽.\n'
 note+='''
5번은 투명 PPF이므로 마지막 전후 비교가 없다. 시공 전 사진은 범퍼 수리 후·PPF 재시공 전이다. 6번은 외장 무광 PPF와 중앙 디스플레이 작업을 소개하며 마지막에 확인된 앞사선 전후 한 쌍과 설명을 함께 유지했다. 윈드쉴드는 소개하지 않는다.

본문 분량은 유지했다. 사진을 늘렸다는 이유로 사진 동작 해설이나 새 작업 사실을 덧붙이지 않았다. 기존 사진은 모두 남겼으며 새 사진은 원본 연락판에서 후보를 확인하고 개별 확대로 선정했다. 사진 수·간격·이번 글자 수는 다른 글의 목표나 검색 노출 공식이 아니다.

확정③본문에서 TXT·HTML·JSON·PDF를 생성하고 최종 PDF 전 페이지를 렌더링해 확인했다. 사진 바이트·순서·문의 링크·본문 일치를 대조했다. 공개 전 확인할 사항은 각 초안⑥에 있다. 원본과 직전 가이드·원고·ZIP을 보존했다. 실제 새 채팅 시험·블로그 게시·새 웹 전수 수집은 하지 않았다. 기존200개 재검토 및 기술자료 기록은 유지한다.
'''
 (target/'README.md').write_text(note)
(R/'README.md').write_text('''# 5·6번 문단 사이 사진 보완

2026-12-06 후속 편집. 충분히 확장한 본문을 그대로 유지하면서 원본 사진을 추가하고 긴 설명 사이로 나누어 배치했다.

- [5번 초안](output/5/초안전체.md)
- [6번 초안](output/6/초안전체.md)
- [본문·사진 비교 지표](검증/문단사진_비교지표.json)
- [최종 패키지 검증](검증/최종패키지_검증.json)

원본1~6과 직전 가이드·원고·ZIP을 보존했다. 새 웹 수집·새 채팅 실행 시험은 하지 않았다. 실제 이미지를 추가·재배치하고 모든 출력과 패키지를 함께 갱신한 기록이다.
''')
print('guides and examples synchronized')
