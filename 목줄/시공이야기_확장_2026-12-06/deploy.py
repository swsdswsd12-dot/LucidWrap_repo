from pathlib import Path
import json,shutil
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';P=BASE/'목줄_test';R=B/'시공이야기_확장_2026-12-06';BACK=BASE/'백업/2026-12-06_시공이야기수정전'
proofs={c:json.loads((R/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]}
for c,x in proofs.items():assert x['visual_review'].startswith('passed:') and x['visual_review_pages']==list(range(1,x['pages']+1))
metrics=json.loads((R/'검증/본문보완_비교지표.json').read_text())
for root in [B,P]:
 for f in (R/'개정가이드').iterdir():shutil.copy2(f,root/f.name)
 target=root/'전문성_작성예시';assert (BACK/root.name/'전문성_작성예시').exists()
 for c in [5,6]:
  if (target/str(c)).exists():shutil.rmtree(target/str(c))
  shutil.copytree(R/'output'/str(c),target/str(c))
  for name in ['사진흐름_수정메모.md','문체보완_비교메모.md']:shutil.copy2(R/str(c)/name,target/str(c)/name)
  if (R/str(c)/'단계근거').exists():shutil.copytree(R/str(c)/'단계근거',target/str(c)/'단계근거',dirs_exist_ok=True)
 if (target/'pdf').exists():shutil.rmtree(target/'pdf')
 shutil.copytree(R/'output/pdf',target/'pdf')
 note='''# 시공자의 작업 이야기로 보완한 최신 예시

개정일: 2026-12-06 후속 수정. 과거5·6번 작업의 예시이며 새 작업 입력이 아니다. 이전 담당자 두 글의 저장된 전문과 원본 설명·사진을 다시 대조했다. 직전 공정 사진은 모두 유지하고, 장면 이름만 붙이던 짧은 설명에 실제 요청·부위별 관심·작업 진행의 연결을 보탰다.

'''
 for c,x in proofs.items():
  m=metrics[str(c)];note+=f'- [{c}번 여섯 부분 초안]({c}/초안전체.md) · [본문 TXT]({c}/게시용본문.txt) · [사진 포함 HTML]({c}/이미지포함.html) · [PDF](pdf/{x["pdf_file"]}) · [비교 메모]({c}/문체보완_비교메모.md). 사진 {x["photo_count"]}회·고유{x["unique_photo_count"]}장, PDF{x["pages"]}쪽.\n'
 note+='\n5번은 투명 PPF이므로 마지막 전후 비교를 넣지 않았다. 시공 전은 범퍼 수리 후·PPF 재시공 전이다. 6번은 외장 무광 PPF와 중앙 디스플레이를 소개하며 기존의 확인된 앞사선 전후 한 쌍을 유지했다. 윈드쉴드는 소개하지 않는다.\n\n분량을 늘리려고 원문에만 있는 보험 처리·제품 성능·약제·특정 공법·검수·고객 발언을 가져오지 않았다. 이 두 사례의 글자 수·증가 배수·사진 수는 다른 글의 목표가 아니다.\n\n확정③본문에서 TXT·HTML·JSON·PDF를 생성하고 최종 전 페이지를 렌더링해 확인했다. 사진 바이트·순서·문의 링크와 본문 일치를 대조했다. 번호판 등 게시 전 확인은 각 초안⑥에 있다. 원본과 이전 버전을 보존했으며 실제 새 채팅 시험이나 블로그 게시는 하지 않았다. 새 웹 전수 수집·기술자료 재조사를 한 것이 아니고 이전200개 재검토 및 기술자료 기록을 유지한다.\n'
 (target/'README.md').write_text(note)
(R/'README.md').write_text('''# 5·6번 시공 이야기 보완

2026-12-06 후속 수정. 이전 담당자 두 글과 원본 자료를 다시 대조하고 공정 사진·순서를 유지하면서 본문의 맥락과 시공자 관점을 충분히 풀었다.

- [5번 초안](output/5/초안전체.md)
- [6번 초안](output/6/초안전체.md)
- [본문 분량·사진 대응](검증/본문보완_비교지표.json)
- [최종 패키지 검증](검증/최종패키지_검증.json)

과거 원문 전문은 앞선 전체 재검토의 저장 자료를 읽었다. 새 전체 수집이나 새 채팅 실행 시험은 하지 않았다. 원본1~6과 직전 가이드·원고·ZIP을 보존했다.
''')
print('guides and examples synchronized')
