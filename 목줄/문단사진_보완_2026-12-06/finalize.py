from pathlib import Path
import hashlib,json,tempfile,subprocess,zipfile,os,sys,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'문단사진_보완_2026-12-06';backup=base/'백업/2026-12-06_문단사진수정전'
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as stream:
  for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
proofs=[json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]]
for x in proofs:assert x['visual_review'].startswith('passed:') and x['visual_review_pages']==list(range(1,x['pages']+1))
proc=subprocess.run([sys.executable,str(p/'검토/validate_package.py'),'--skip-manifest'],capture_output=True,text=True)
assert proc.returncode==0,proc.stdout+proc.stderr
result=json.loads(proc.stdout);result.update(date='2026-12-06',actual_new_chat_test=False,scope='5·6번 문단 사이 사진 후속 수정; 기존200개 재검토 기록 유지')
(p/'검토/문단사진_패키지검사.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
metrics=json.loads((r/'검증/문단사진_비교지표.json').read_text())
report=f'''# 2026-12-06 문단 사이 사진 보완 후 최신 검토

이 절이 최신 후속 수정이며 아래는 이전 단계의 보존 기록이다. 실제 새 채팅 시험·블로그 게시는 하지 않았다.

## 본문과 사진

두 사례의 직전 본문 문장과 순서를 유지하고 사진을 문단 사이로 나누어 배치했다. 5번은 12→16회(고유16장),6번은 25→34회(고유33장)이며 기존 사용 사진은 모두 남겼다. 5번 원본25장·6번 원본169장을 연락판에서 확인하고, 추가한5번4장·6번9장은 개별 확대 확인했다. 모든 원본을100%로 개별 확대 확인했다고 주장하지 않는다.

본문 분량은 제목·사진 표시·문의 링크·공백 제외5번1339자,6번1985자를 그대로 유지했다. 사진 없이 이어지는 최장 설명은 같은 기준으로5번357→163자,6번313→148자로 줄었다. 이 수치는 이번 편집 결과이며 사진 수·간격·분량이나 검색 노출의 고정 공식이 아니다.

투명 PPF의 마지막 비교 제외,무광 PPF의 확인된 전후 비교 쌍 유지,윈드쉴드 제외와 사실·시공 구분은 그대로다. 새로운 시공 사실이나 관리 설명을 추가하지 않았다. 기존200개 전체 재검토와 기술자료 기록은 보존했으며 이번에 웹을 새로 전수 수집하지 않았다.

## 출력 검토

동일한③본문에서 TXT·HTML·JSON·PDF를 생성했다. 5번 PDF{proofs[0]['pages']}쪽,6번 PDF{proofs[1]['pages']}쪽으로 최종{sum(x['pages'] for x in proofs)}쪽을 실제 렌더로 확인했다. 본문 추출·사진 그리기 순서·문의 링크·원본 사진 바이트를 대조했다. 정적 검사기는PDF를 새로 렌더하지 않고 검토한 파일 해시를 대조한다.

[정적 패키지 검사](문단사진_패키지검사.json)는 이 보고서를 추가하기 전의 기록이다. 이어 SHA256 목록·ZIP CRC·폴더와의 전 파일 일치를 확인하고ZIP만 별도 임시폴더에 풀어 검사한다. 최종 결과는 제작 폴더의 검증/최종패키지_검증.json에 남긴다.

---

# 이전 단계의 보존 기록

'''
f=p/'검토/독립성_검토결과.md';f.write_text(report+f.read_text())
manifest=p/'검토/파일목록_SHA256.json';files={f.relative_to(p).as_posix():digest(f) for f in sorted(p.rglob('*')) if f.is_file() and f!=manifest}
manifest.write_text(json.dumps({'date':'2026-12-06','revision':'문단 사이 사진 보완','scope':'자기 자신 제외 최신 패키지 전체 파일','files':files},ensure_ascii=False,indent=2))
target=base/'목줄_test.zip';build=base/'.목줄_test.interleave.build.zip';oldhash=digest(target);assert oldhash==digest(backup/'목줄_test_수정전.zip')
allfiles=sorted(f for f in p.rglob('*') if f.is_file())
with zipfile.ZipFile(build,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in allfiles:z.write(f,Path(p.name)/f.relative_to(p))
print('ZIP generated',build.stat().st_size,flush=True)
with zipfile.ZipFile(build) as z:
 assert z.testzip() is None
 expected={str(Path(p.name)/f.relative_to(p)):digest(f) for f in allfiles};assert set(z.namelist())==set(expected)
 for name in z.namelist():
  assert not Path(name).is_absolute() and '..' not in Path(name).parts
  assert hashlib.sha256(z.read(name)).hexdigest()==expected[name]
 with tempfile.TemporaryDirectory(prefix='lucidwrap_interleave_zip_',dir='/private/tmp') as td:
  z.extractall(td);run=subprocess.run([sys.executable,str(Path(td)/p.name/'검토/validate_package.py')],capture_output=True,text=True);assert run.returncode==0,run.stdout+run.stderr
  isolated=json.loads(run.stdout);assert isolated['ok']
os.replace(build,target)
for f in (r/'개정가이드').iterdir():assert f.read_bytes()==(b/f.name).read_bytes()==(p/f.name).read_bytes()
originals=json.loads((b/'사진흐름_간결화_2026-12-05/검증/원본_SHA256_수정전.json').read_text())
assert all((base/name).is_file() and digest(base/name)==h for name,h in originals.items())
(r/'검증/원본보존_검증.json').write_text(json.dumps({'date':'2026-12-06','files_checked':len(originals),'all_unchanged':True},ensure_ascii=False,indent=2))
record={'date':'2026-12-06','revision':'문단 사이 사진 보완','zip_file':'목줄_test.zip','archive_bytes':target.stat().st_size,'archive_sha256':digest(target),'zip_crc':'passed','zip_files_equal_to_folder':True,'isolated_zip_validation':isolated,'guides_synchronized':len(list((r/'개정가이드').iterdir())),'prior_archive_preserved':True,'prior_archive_sha256':oldhash,'original_files_unchanged':len(originals),'actual_new_chat_test':False,'reviewed_pdf_pages':sum(x['pages'] for x in proofs),'pdf_records':proofs,'revision_metrics':metrics}
(r/'검증/최종패키지_검증.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
for name in ['prepare','build','deploy','finalize']:shutil.copy2('/private/tmp/lucid_interleave_'+name+'.py',r/(name+'.py'))
print(json.dumps({'zip':str(target),'bytes':target.stat().st_size,'files':len(allfiles),'crc':'passed','isolated_ok':isolated['ok'],'pages_reviewed':record['reviewed_pdf_pages'],'originals_unchanged':len(originals)},ensure_ascii=False))
