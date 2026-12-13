from pathlib import Path
import hashlib,json,shutil,tempfile,subprocess,zipfile,os
r=Path(__file__).resolve().parent;b=r.parent;base=b.parent;p=base/'목줄_test'
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
# Current static result before adding the final audit record.
proc=subprocess.run(['python3',str(p/'검토/validate_package.py'),'--skip-manifest'],capture_output=True,text=True,check=True)
result=json.loads(proc.stdout);result.update({'date':'2026-12-04','actual_new_chat_test':False,'scope':'최신 가이드·기술 출처·예시의 내부 경로, 자료 기록, 본문/사진/링크, 검토 PDF 해시 검사'})
(p/'검토/전문지식_패키지검사.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
f=p/'검토/독립성_검토결과.md';old=f.read_text()
if old.startswith('# 전문 지식 보강 후 최신 검토'):
 old=old.split('# 이전 단계의 보존 기록',1)[1].strip()+'\n'
f.write_text('''# 전문 지식 보강 후 최신 검토

검토일: 2026-12-04. 이 절이 현재 개정의 검토다. 아래에는 두 이전 단계의 검토 기록을 보존했다. 실제 새 사용자 채팅에 다시 업로드해 생성한 시험은 하지 않았다.

## 지침과 조사 범위

12 전문 설명·차량 도입, 13 필름 기술 핵심 참조와 분야별 자료를 추가했다. 이전 사진 동작 묘사 위주 지시를 원리·선택·마감·관리의 고객 가치 설명으로 고쳤고, K 일반 기술·V 공식 차종 정보와 실제 현장 사실을 구분했다. 시작 안내·첫 메시지·입력·출력·체크리스트도 일치시켰다.

제조사·자동차 제조사47개 URL과 참고·보류한 지역 공급자2개 URL을 출처 대장에 구분했다. 49개가 모두 제품 시험이나 보증 검증 결과라는 의미는 아니다. 관련 본문·문서버전·시장·제품을 확인했으며, 일부 핵심PDF의 표는 실제 렌더 이미지로 추가 대조했다. 확인 범위와 접근 실패는 기술자료/검증_범위.md에 기록했다.

별도 검토자가 주요 지침11개와 두 최신 초안 전문을 읽어 근거 구분·시공 분리·작성자의 공식 조사 책임·미확인 수행 사실 금지가 일관되는지 점검했고 필수 수정 사항을 찾지 못했다. 모든 옛 사례를 필수로 다시 읽지 않고 가이드·해당 분야 지식·새 작업 자료로 작성할 수 있다.

## 예시 출력 검증

5번은6쪽/사진8장, 6번은11쪽/사진23장이다. 최종 PDF17쪽 전부 실제 열어 한글·사진·문단 연결·쪽번호·문의 표시를 확인했다. MD③·TXT·JSON·HTML의 본문·사진 순서·링크, PDF 추출문·실제 이미지 그리기 순서·링크 주석을 대조했다. 선택 원본31개 바이트도 실제 원본과 같았다.

출력검증.json의 PDF 해시와 현재 파일을 대조한다. 표준 라이브러리 패키지 검사기는 PDF 문장을 다시 추출하지 않으며 검토한 해시와 같은 파일인지 확인한다. 새 채팅이 기록을 읽은 일을 직접 시각 검수했다고 표현하지 않는다.

## 파일·독립 사용 검사

[최신 정적 검사 결과](전문지식_패키지검사.json)는 이 기록을 추가하기 전 실행 결과다. 내부 파일 참조·사진 목록·기술 출처 대장·현재 예시 파일 검사를 통과했다. 공식 웹 주소의 home 경로 구간을 로컬 절대 경로로 오인하지 않도록 URL과 파일 경로 검사를 구분했다.

사례5-6_개선근거는 이전 비교 요약이고, 최신 원고·사진·PDF는 전문성_작성예시에 있다. 중복 고해상도 사진을 패키지 안에 이중 보관하지 않았다. 이전 결과는 원래 프로젝트의 당시 작업 폴더와 수정 전 ZIP에 보존했으며, 새 채팅이 그 외부 위치에 접근할 필요는 없다.

최종 파일 해시 목록을 생성하고 ZIP의 CRC·경로·폴더와의 파일 해시 일치를 검사한다. ZIP만 임시 폴더에 풀어 표준 검사기를 실행한 결과는 제작 폴더의 최종패키지_검증.json에 기록한다. 이 검사는 이전 대화·원본 사진 폴더·외부 웹에 접근하지 않는다.

## 그대로 유지한 범위

원본1~6·사용자 제공 PDF는 수정하지 않았다. 매장 정보·네이버 검색 공식 안내는 기존 확인일2026-12-03을 유지한다. 이번2026-12-04 기술 조사와 현재 운영 정보 재확인은 별개다. 연구한 필름 제품을 매장 실제 취급 제품으로 새로 확정하지 않았다.

---

# 이전 단계의 보존 기록

'''+old)
manifest=p/'검토/파일목록_SHA256.json'
files={x.relative_to(p).as_posix():digest(x) for x in sorted(p.rglob('*')) if x.is_file() and x!=manifest}
manifest.write_text(json.dumps({'date':'2026-12-04','scope':'자기 자신을 제외한 최신 패키지 전체 파일','files':files},ensure_ascii=False,indent=2))
# Build and verify before replacing the previous published archive.
target=base/'목줄_test.zip';build=base/'.목줄_test.professional.build.zip'
backup=base/'백업/2026-12-04_전문지식보강전/목줄_test_수정전.zip'
oldhash=digest(target);assert oldhash==digest(backup)
allfiles=sorted(x for x in p.rglob('*') if x.is_file())
with zipfile.ZipFile(build,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in allfiles:z.write(f,Path(p.name)/f.relative_to(p))
print('ZIP generated',build.stat().st_size,flush=True)
with zipfile.ZipFile(build) as z:
 assert z.testzip() is None
 expected={str(Path(p.name)/f.relative_to(p)):digest(f) for f in allfiles}
 assert set(z.namelist())==set(expected)
 for name in z.namelist():
  assert not Path(name).is_absolute() and '..' not in Path(name).parts
  assert hashlib.sha256(z.read(name)).hexdigest()==expected[name]
 with tempfile.TemporaryDirectory(prefix='lucidwrap_professional_zip_',dir='/private/tmp') as td:
  z.extractall(td)
  result=subprocess.run(['python3',str(Path(td)/p.name/'검토/validate_package.py')],capture_output=True,text=True)
  if result.returncode:print(result.stdout,flush=True);raise RuntimeError('isolated validation failed')
  isolated=json.loads(result.stdout);assert isolated['ok']
  print('Isolated archive passed',isolated['counts']['files'],flush=True)
os.replace(build,target)
for f in (r/'개정가이드').iterdir():
 if f.is_file():assert (b/f.name).read_bytes()==(p/f.name).read_bytes()
for f in (b/'기술자료').iterdir():
 if f.is_file():assert f.read_bytes()==(p/'기술자료'/f.name).read_bytes()
record={'date':'2026-12-04','zip_file':'목줄_test.zip','archive_bytes':target.stat().st_size,'archive_sha256':digest(target),'zip_crc':'passed','zip_files_equal_to_folder':True,'isolated_zip_validation':isolated,'guides_synchronized':15,'technical_files_synchronized':len(list((p/'기술자료').iterdir())),'prior_archive_preserved':True,'prior_archive_sha256':oldhash,'actual_new_chat_test':False,'reviewed_pdf_pages':17,'pdf_records':[json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]]}
(r/'검증/최종패키지_검증.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
print(json.dumps({'zip':str(target),'bytes':target.stat().st_size,'files':len(allfiles),'crc':'passed','isolated_ok':isolated['ok'],'guides':15,'technical_source_urls':49,'pdf_pages_reviewed':17},ensure_ascii=False))
