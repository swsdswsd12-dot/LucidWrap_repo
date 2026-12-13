from pathlib import Path
import shutil,json,hashlib
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';P=BASE/'목줄_test';S=Path('/private/tmp/lucid_ai_rules_2026-12-08');R=B/'AI초안검수_보완_2026-12-08';BACK=BASE/'백업/2026-12-08_AI초안검수수정전'
names=json.loads((S/'changed_files.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
 return h.hexdigest()
assert not BACK.exists();BACK.mkdir(parents=True)
for root in [B,P]:
 for n in names:
  src=root/n
  if src.exists():dst=BACK/root.name/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 if (root/'검토').exists():shutil.copytree(root/'검토',BACK/root.name/'검토')
shutil.copy2(BASE/'목줄_test.zip',BACK/'목줄_test_수정전.zip')
R.mkdir();(R/'검증').mkdir();shutil.copytree(S,R/'개정파일')
# Snapshot immutable original sources and published example assets.
originals={str(p.relative_to(BASE)):sha(p) for c in range(1,7) for p in (BASE/str(c)).rglob('*') if p.is_file()}
unchanged={str(p.relative_to(B)):sha(p) for p in (B/'전문성_작성예시').rglob('*') if p.is_file() and p.suffix in ['.pdf','.jpeg','.jpg','.png','.txt','.html','.json']}
(R/'검증/보존대상_SHA256.json').write_text(json.dumps({'originals':originals,'prior_example_assets':unchanged},ensure_ascii=False,indent=2))
for root in [B,P]:
 for n in names:
  dest=root/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/n,dest)
# Make the new mandatory rule an offline package dependency.
v=P/'검토/validate_package.py';text=v.read_text();assert '14_AI초안작성과검수_지침.md' not in text;text=text.replace("required=[","required=['14_AI초안작성과검수_지침.md',",1);v.write_text(text)
sources=[
 {'name':'블로그 검색 제한 기준','url':'https://help.naver.com/service/5626/bookmark/22928?lang=ko&osType=COMMONOS-1','scope':'네이버 블로그 검색','method':'검색 도구에서는 메뉴만 반환; 브라우저에서 펼쳐진 본문 확인','status':'본문 확인'},
 {'name':'콘텐츠 작성 권장 사항','url':'https://searchadvisor.naver.com/guide/content-basic','scope':'웹사이트용 참고; 블로그 전용 규정으로 전용하지 않음','method':'웹 도구 본문','status':'본문 확인'},
 {'name':'웹 콘텐츠 스팸사례','url':'https://searchadvisor.naver.com/guide/content-abusing','scope':'웹 콘텐츠·사이트용 참고','method':'웹 도구 본문','status':'본문 확인'},
 {'name':'C-RANK 소개','url':'https://help.naver.com/service/5626/contents/22927?osType=COMMONOS','scope':'블로그 랭킹 개요','method':'검색 도구에서는 메뉴만 반환; 브라우저 본문','status':'본문 확인'},
 {'name':'D.I.A. 소개','url':'https://help.naver.com/service/5626/contents/22926?osType=COMMONOS','scope':'D.I.A. 소개. D.I.A.+ 세부 구현 확인 아님','method':'검색 도구에서는 메뉴만 반환; 브라우저 본문','status':'본문 확인'}]
for x in sources:x['checked_date']='2026-12-08';x['timezone']='Asia/Seoul';x['publisher']='NAVER';x['revision_date_inferred']=False
source_record={'sources':sources,'not_tested':['네이버 게시','검색 노출 효과','필터 효과','실제 새 채팅 실행'],'unchanged_information':['현재 매장 정보 재확인 없음','제품 기술자료 재조사 없음','과거 전체 블로그 재분석 없음']}
(P/'검토/AI작성_공식출처.json').write_text(json.dumps(source_record,ensure_ascii=False,indent=2));(R/'공식출처.json').write_text(json.dumps(source_record,ensure_ascii=False,indent=2))
(R/'수정파일목록.json').write_text(json.dumps(names,ensure_ascii=False,indent=2))
(R/'README.md').write_text('''# AI 초안 작성·검수 지침 개정

개정일:2026-12-08. 신규14를 필수 기준에 추가하고 기존 가이드·작성 절차·입력 양식·최종 검토표·시작 프롬프트를 같은 기준으로 갱신했다.

- [수정 파일 목록](수정파일목록.json)
- [공식 자료 확인 범위](공식출처.json)
- [최종 패키지 검토](검증/최종패키지_검증.json)

기존의 일반 목표를 작업자 의도로 표현할 수 있던 허용을 직접 수정했다. 과거5·6번 본문·PDF는 재작성하지 않고 예시 안내와 초안 바깥에 현행 기준의 한계를 표시했다. 원본1~6과 예시의 사진·본문 TXT·HTML·PDF를 보존했다. 새 채팅 실행·게시·검색/필터 효과는 시험하지 않았다.
''')
print(json.dumps({'backup':str(BACK),'revision':str(R),'files_synchronized':len(names),'original_files':len(originals)},ensure_ascii=False))
