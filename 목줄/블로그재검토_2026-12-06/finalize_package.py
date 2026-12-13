from pathlib import Path
import hashlib,json,tempfile,subprocess,zipfile,os,sys,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'블로그재검토_2026-12-06';backup=base/'백업/2026-12-06_블로그재검토전'
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as stream:
  for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
proofs=[json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]]
for x in proofs:assert x['visual_review'].startswith('passed:') and x['visual_review_pages']==list(range(1,x['pages']+1))
proc=subprocess.run([sys.executable,str(p/'검토/validate_package.py'),'--skip-manifest'],capture_output=True,text=True)
assert proc.returncode==0,proc.stdout+proc.stderr
result=json.loads(proc.stdout);result.update(date='2026-12-06',actual_new_chat_test=False)
(p/'검토/전체재검토_패키지검사.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
report='''# 2026-12-06 전체 재검토 개정 후 최신 검토

아래 이전 기록보다 이 절이 현재 개정의 검토다. 실제 새 채팅 생성·업로드·초안 작성 시험은 하지 않았다.

## 반영한 변경

기존4개를 포함한 공개200개 본문·게시 정지 이미지 구성을 다시 읽고, 실제 공정 단계가 보이는 사진 흐름을 가이드에 반영했다. ‘핵심2~4개’ 편집 제안은 폐기하고 투명 PPF의 마지막 비교는 제외했다. 이전196개 분석·기술자료·사실검증·시공분리·공식 검색 원칙은 보존했다.

현재 재검토는 본문200개와 이미지 요소8,147개를 담은 연락판333장이다. 동영상 미재생과 저장 이미지 재사용 범위는 재검토근거_2026-12-06/README.md에 구분했다. 외부 정보 전체를 최신 사실로 검증한 작업은 아니다.

## 파일과 출력 검사

필수 가이드14개를 실제로 대조해 최신 지시의 충돌·필수규칙 누락을 확인했다. 변경 결정표의 오래된 현재 날짜를 수정하고12-06결정을 추가했다. 시작 안내·첫 메시지·작업 입력/출력·최종 검토를 함께 맞췄다.

5번12장·4쪽,6번25배치24장·8쪽이다. 최종 PDF12쪽을 실제 렌더로 열어 한글·사진 묶음·캡션·문단 연결·잘림을 확인했다. MD③·TXT·JSON·HTML·PDF 본문과 사진 순서·문의 링크가 일치한다. 표준검사기는 PDF를 다시 렌더하지 않고 시각검토한 파일의 해시를 대조한다.

[패키지 정적 검사](전체재검토_패키지검사.json)는 이 보고서 추가 전 실행 기록이다. 이후 SHA256 목록과 ZIP CRC·전 파일 대응을 검사하고, ZIP만 임시 폴더에 풀어 패키지 검사기를 실행한다. 이 절은 실제 새 채팅 시험이라고 표현하지 않는다. 제작 폴더의 최종패키지_검증.json에 최종 수치가 남는다.

원본1~6의983개 파일과 이전 가이드·원고·ZIP은 보존한다. 생성된 선택 사진은 원본 바이트를 유지했으며 게시 전 개인정보 처리는 별도 확인 사항이다.

---

# 이전 단계의 보존 기록

'''
f=p/'검토/독립성_검토결과.md';f.write_text(report+f.read_text())
manifest=p/'검토/파일목록_SHA256.json'
files={f.relative_to(p).as_posix():digest(f) for f in sorted(p.rglob('*')) if f.is_file() and f!=manifest}
manifest.write_text(json.dumps({'date':'2026-12-06','scope':'자기 자신 제외 최신 패키지 전체 파일','files':files},ensure_ascii=False,indent=2))
target=base/'목줄_test.zip';build=base/'.목줄_test.rereview.build.zip';oldhash=digest(target)
assert oldhash==digest(backup/'목줄_test_수정전.zip')
allfiles=sorted(f for f in p.rglob('*') if f.is_file())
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
 with tempfile.TemporaryDirectory(prefix='lucidwrap_rereview_zip_',dir='/private/tmp') as td:
  z.extractall(td)
  run=subprocess.run([sys.executable,str(Path(td)/p.name/'검토/validate_package.py')],capture_output=True,text=True)
  assert run.returncode==0,run.stdout+run.stderr
  isolated=json.loads(run.stdout);assert isolated['ok']
os.replace(build,target)
for f in (r/'개정가이드').iterdir():assert f.read_bytes()==(b/f.name).read_bytes()==(p/f.name).read_bytes()
originals=json.loads((b/'사진흐름_간결화_2026-12-05/검증/원본_SHA256_수정전.json').read_text())
assert all((base/name).is_file() and digest(base/name)==h for name,h in originals.items())
(r/'검증/원본보존_검증.json').write_text(json.dumps({'date':'2026-12-06','files_checked':len(originals),'all_unchanged':True},ensure_ascii=False,indent=2))
record={'date':'2026-12-06','zip_file':'목줄_test.zip','archive_bytes':target.stat().st_size,'archive_sha256':digest(target),'zip_crc':'passed','zip_files_equal_to_folder':True,'isolated_zip_validation':isolated,'guides_synchronized':len(list((r/'개정가이드').iterdir())),'prior_archive_preserved':True,'prior_archive_sha256':oldhash,'original_files_unchanged':len(originals),'actual_new_chat_test':False,'reviewed_pdf_pages':sum(x['pages'] for x in proofs),'pdf_records':proofs}
(r/'검증/최종패키지_검증.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
shutil.copy2('/private/tmp/lucid_revisit_finalize.py',r/'finalize_package.py')
shutil.copy2('/private/tmp/lucid_integrate_review.py',r/'integrate_review.py')
shutil.copy2('/private/tmp/lucid_revisit_collect.py',r/'collect_review.py')
print(json.dumps({'zip':str(target),'bytes':target.stat().st_size,'files':len(allfiles),'crc':'passed','isolated_ok':isolated['ok'],'pages_reviewed':record['reviewed_pdf_pages'],'originals_unchanged':len(originals)},ensure_ascii=False))
