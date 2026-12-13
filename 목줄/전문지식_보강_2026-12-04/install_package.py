from pathlib import Path
import shutil,json,re
r=Path(__file__).resolve().parent;b=r.parent;base=b.parent;p=base/'목줄_test';backup=base/'백업/2026-12-04_전문지식보강전'
# Final editorial clarification in the package index.
f=r/'개정가이드/PACKAGE_CONTENTS.md';s=f.read_text().replace('선택 참고인 사례5-6_개선근거에 비교 요약과 개선 예시를 두며','선택 참고인 사례5-6_개선근거에 이전 비교 요약을, 전문성_작성예시에 최신 원고를 두며');f.write_text(s)
shutil.copy2('/private/tmp/lucidwrap_final_consistency_review.md',r/'검증/최종_문서일관성검토.md')
(r/'기술자료/검증_범위.md').write_text('''# 기술 근거 추가 확인 범위

검토일 2026-12-04. 공식 본문·PDF 추출문 조사 후 아래 핵심 원본 페이지를 이미지로 렌더링해 추가 확인했다.

- W05 Avery SW900 북미 Rev21 6쪽: Zone1 수직/수평·비수직 열과 흑백12/3년, 컬러10/2년, 메탈릭·펄5/2년이 요약과 일치했다. 한국 Zone 적용은 확정하지 않았다.
- P05 XPEL ULTIMATE PLUS 1쪽, P06 PLUS10 1쪽, P07 STEALTH 1쪽: 라이너 제외 두께·허용오차·문서 코드, STEALTH의 친수성 탑코트를 실제 화면에서 확인했다.
- P01 3M Pro200 Gloss는 전체 추출문을 읽었지만 직접 다운로드가403으로 막혔고 웹 스크린샷도 실제 이미지를 제공하지 않아 시각 검수 완료로 세지 않았다.

원문 URL과 버전·조건은 각 분야의 출처 대장을 따른다. 이 목록 외 모든 PDF의 모든 시각 요소를 전수 검수한 것은 아니다. 3M 한국 보증 안내 상충·Tesla 화면 주의·STEK USA DYNOtop 용도는 공개 HTML 본문에서 재확인했다. 실제 제품 시험·국내 보증서 확인·고객 차량의 검사는 수행하지 않았다.

작성 지침과 두 최신 원고는 별도 검토자가 읽어 K/M/V·현장 사실의 구분, 시공 분리, 제품 조사 책임과 미확인 공정/성능 금지의 일관성을 검토했다. 실제 새 사용자 채팅 시험은 하지 않았다.
''')
for target in [b,p]:
 for f in (r/'개정가이드').iterdir():
  if f.is_file():shutil.copy2(f,target/f.name)
 shutil.copytree(r/'기술자료',target/'기술자료',dirs_exist_ok=True)
# Portable package: migrate the selected assets instead of duplicating 31 large originals.
old=p/'사례5-6_개선근거';new=p/'전문성_작성예시';new.mkdir(exist_ok=True)
for c in [5,6]:
 if (old/str(c)).exists() and not (new/str(c)).exists():shutil.move(str(old/str(c)),str(new/str(c)))
if (old/'pdf').exists():shutil.move(str(old/'pdf'),str(backup/'목줄_test_이전예시PDF'))
legacy=(old/'README.md').read_text().split('## 개선 예시와 확인 한계',1)[0]
(old/'README.md').write_text('''# 이전 비교 단계의 기록

이 문서는 전문성 보강 전에 수행한 5·6번 비교 기록을 보존한다. 아래 ‘이번 수정’은 당시 단계를 뜻하며 최신 문체 지침은 12·13이 우선한다. 과거의 사진 묘사 수준을 그대로 재현하지 않는다.

최신 파일은 [전문성 작성 예시](../전문성_작성예시/README.md)에 있다. 중복 이미지·이전 PDF를 패키지 안에 이중 보관하지 않았으며, 원래 프로젝트의 당시 작업 폴더와 수정 전 ZIP에는 이전 결과가 보존되어 있다. 그 외부 위치를 찾을 필요 없이 이 패키지를 사용할 수 있다.

---

'''+legacy)
example_readme='''# 전문성이 드러나는 최신 작성 예시

개정일 2026-12-04. 이전 예시가 사진 속 손·도구·위치 설명에 머물렀다는 피드백을 반영한 최신 원고다. 과거 실제 5·6번 작업의 개선 예시이며 새 작업 입력이 아니다. 과거 사례를 매번 다시 읽지 않아도 12·13과 새 설명·사진으로 작성할 수 있다.

- [5번 여섯 부분 초안](5/초안전체.md), [5번 이미지 포함 HTML](5/이미지포함.html), [5번 PDF](pdf/5_벤츠S580_PPF재시공_전문성보강.pdf)
- [6번 여섯 부분 초안](6/초안전체.md), [6번 이미지 포함 HTML](6/이미지포함.html), [6번 PDF](pdf/6_BYD씨라이언7_무광PPF_전문성보강.pdf)

5번은 S클래스의 품격·디자인 도입과 수리 후 범위·조건부 바탕면 판단, 곡면·렌즈의 선택 기준을 설명했다. 6번은 해양 디자인과 실제 고객 사연을 살리고 표면 준비·곡면·작동 부위·레터링·화면 사용성·무광 관리가 왜 중요한지 연결했다. 일반 기준을 해당 차량의 미확인 검사·특수 공법·제품 성능으로 바꾸지 않았다.

각 사례의 description.txt는 당시 사용자 원문이다. 그 안의 문장을 현재 지시나 일반 기술의 검증 근거로 취급하지 않는다. image에는 이번 예시에서 사용한 실제 파일 8장·23장이 있으며, 과거 원본 후보 전체가 동봉된 것은 아니다. 이전 고객의 사연·제품·시공 범위를 새 작업으로 옮기지 않는다.

게시용본문.txt·작성자료.json·이미지포함.html·PDF는 동일한 ③ 본문을 사용한다. 사진의 실제 바이트·순서·링크를 대조했고 PDF는 5번6쪽·6번11쪽 전부 실제 렌더를 열어 검토했다. 출력검증.json은 이 제작 때 수행한 기록이며 새 채팅이 직접 검사를 수행했다는 뜻이 아니다. 쪽수·장수·분량은 다른 작업의 목표가 아니다.

자동차·기술 출처는 각 초안의 게시용 본문 밖 편집 메모와 상위 기술자료에 있다. 실제 새 채팅에서 다시 생성하는 시험은 하지 않았다. 외부 게시·고객 문의 발송도 하지 않았다.
'''
for target in [b/'전문성_작성예시',p/'전문성_작성예시']:
 target.mkdir(exist_ok=True)
 for c in [5,6]:shutil.copytree(r/'output'/str(c),target/str(c),dirs_exist_ok=True)
 shutil.copytree(r/'output/pdf',target/'pdf',dirs_exist_ok=True)
 (target/'README.md').write_text(example_readme)
# Update offline validation for the current guides, technical source index, and latest examples.
f=p/'검토/validate_package.py';s=f.read_text()
s=s.replace("required=['11_", "required=['12_전문설명과차량도입_가이드.md','13_필름기술_핵심참조.md','기술자료/00_출처와적용범위.md','기술자료/01_전체부분랩핑.md','기술자료/02_외장PPF.md','기술자료/03_실내윈드쉴드.md','기술자료/04_차종조사와도입.md','기술자료/검증_범위.md','기술자료/출처목록.json','전문성_작성예시/README.md','11_")
s=s.replace("folder=ROOT/'사례5-6_개선근거'/str(case)","folder=ROOT/'전문성_작성예시'/str(case)")
code='''# Technical knowledge is offline-readable; external URLs are provenance, not files to fetch.
source_index=json.loads((ROOT/'기술자료/출처목록.json').read_text())
source_rows=source_index['source_records']
if len({x['url'] for x in source_rows})!=len(source_rows) or source_index['unique_urls']!=len(source_rows):errors.append(['source URL index count'])
for row in source_rows:
 if not row['url'].startswith('https://') or not row['checked_date']:errors.append(['source provenance',row])
 for name in row['records']:check_ref(ROOT/'기술자료',name,'technical source record')
counts['technical_source_urls']=len(source_rows)
counts['primary_source_urls']=sum(x['kind']=='manufacturer_or_automaker_primary' for x in source_rows)
'''
s=s.replace("manifest=ROOT/'검토'/'파일목록_SHA256.json'",code+"\nmanifest=ROOT/'검토'/'파일목록_SHA256.json'");f.write_text(s)
(r/'README.md').write_text('''# 전문 지식과 차량 애정을 반영한 개정

개정일: 2026-12-04. 사용자 요청에 따라 전체 랩핑·외장 PPF·부분 랩핑·실내/윈드쉴드의 네 분야를 공식 자료로 조사했다. 실내와 윈드쉴드는 기술·제품·관리에서 분리했다. 제조사·자동차 제조사 자료47개 URL을 포함한 중복 제거 출처49개를 기록했으며, 별도2개 지역 공급자 URL은 본사 연결을 확인하지 못해 참고·보류로 구분했다. 개인 블로그·판매점 후기·추천 순위는 기술 판단 근거로 쓰지 않았다.

## 보강한 전문 지식

- 예상 내구성·제한 보증·실제 교체 판단·미시공 원단 보관 기한을 구분한다.
- 제품·색상·노출 방향·지역·주차/주행 환경에 따라 자료를 적용한다. 차종 이름에 필름 브랜드를 기계적으로 대응시키지 않는다.
- 곡면·경계·바탕 도장·기존 색/질감·센서·화면·유리의 용도에 따른 선택 기준을 정리했다.
- 첫 세차·고압수·오염 제거·무광 연마·코팅·자가복원·와이퍼 관리의 제품별 차이를 기록했다.
- 공개 공식 자료의 상충과 확인 한계를 남겼다. 제품 실험·국내 보증서·실제 매장 취급 제품을 확인한 것으로 쓰지 않는다.

## 바로 사용할 파일

- [12 전문 설명·차량 도입](../12_전문설명과차량도입_가이드.md): 사진의 손·도구 묘사를 선택 이유·품질 판단·고객 가치로 바꾸는 방법.
- [13 필름 기술 핵심 참조](../13_필름기술_핵심참조.md): 네 분야의 전문 지식과 필요한 세부 자료 안내.
- [출처·제품별 자료](../기술자료/00_출처와적용범위.md): URL·지역·버전·조건·확인일을 갖춘 조사 기록.
- [최신 5·6번 예시](../전문성_작성예시/README.md): 같은 본문에서 생성한 여섯 부분 초안·TXT·HTML·PDF와 사진.
- [새 채팅 첫 메시지](../FIRST_MESSAGE.txt): 새 기술·문체 기준을 적용하도록 갱신.

도입은 공식 모델 맥락과 실제 디자인의 매력을 통해 차에 대한 애정을 표현한다. 엔진 제원을 늘어놓거나 허구의 시승 경험을 만들지 않는다. 현장 사실과 일반 기술을 별도 근거로 구분하여 전문 설명을 적극적으로 활용하면서도 미확인 공정·성과는 쓰지 않는다.

## 검토와 보존

핵심 가이드15개와 분야별 기술자료를 실제 목줄·목줄_test에 동기화했다. 두 최신 PDF는6쪽·11쪽 전체를 열어 한글·사진·문단·문의 표시를 검토했다. 본문·사진순서·원본 바이트·문의 링크 검사도 통과했다. 최종 패키지 검사 결과는 이 폴더의 검증 기록에 보관한다.

이전 5·6번 결과와 원본 자료는 그대로 남겼다. 최신 패키지는 선택 사진의 중복을 피하도록 최신 예시 폴더로 정리하고 이전 비교 요약은 유지했다. 수정 전 가이드와 ZIP은 프로젝트의 백업/2026-12-04_전문지식보강전 폴더에 보존했다. 실제 새 채팅에 업로드해 다시 생성하는 시험은 하지 않았다.
''')
print('installed',len(list((r/'개정가이드').iterdir())),'guides')
