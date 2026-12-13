from pathlib import Path
import hashlib,json,tempfile,subprocess,zipfile,os,sys,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'시공이야기_확장_2026-12-06';backup=base/'백업/2026-12-06_시공이야기수정전'
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as stream:
  for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
proofs=[json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]]
for x in proofs:assert x['visual_review'].startswith('passed:') and x['visual_review_pages']==list(range(1,x['pages']+1))
proc=subprocess.run([sys.executable,str(p/'검토/validate_package.py'),'--skip-manifest'],capture_output=True,text=True)
assert proc.returncode==0,proc.stdout+proc.stderr
result=json.loads(proc.stdout);result.update(date='2026-12-06',actual_new_chat_test=False,scope='5·6번 시공 이야기 후속 수정; 기존200개 재검토 기록 유지')
(p/'검토/시공이야기_패키지검사.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
metrics=json.loads((r/'검증/본문보완_비교지표.json').read_text())
report=f'''# 2026-12-06 시공 이야기 보완 후 최신 검토

이 절이 최신 후속 수정의 검토이며 아래는 이전 단계 기록이다. 실제 새 채팅 시험이나 블로그 게시를 하지 않았다.

## 본문과 사진

이전 담당자5·6번의 저장된 전체 본문, 실제 사용자 설명과 현재 사진을 다시 대조했다. 장면 표지에 그친 짧은 글에 입고·선택 맥락과 부위별 작업의 관심·진행을 보탰다. 이번에 웹 전체를 다시 수집하지는 않았다. 기존200개 재검토 기록은 그대로 보존한다.

제목·사진표시·문의링크·공백 제외 본문은5번 {metrics['5']['before_characters']}→{metrics['5']['after_characters']}자,6번 {metrics['6']['before_characters']}→{metrics['6']['after_characters']}자다. 분량 수치·증가 배수는 이번 편집 결과이며 이후 글의 목표나 검색 노출 공식이 아니다. 사진5번12회·12고유,6번25회·24고유와 등장 순서를 유지했다.

미확인 보험·제품·공법·검수·고객 발언은 추가하지 않았다. 투명 PPF의 마지막 비교 제외와 무광 PPF의 확인된 선택 비교를 유지한다. 원본1~6 및 직전 가이드·원고·ZIP을 보존한다.

## 출력 검토

동일한③본문에서 TXT·HTML·JSON·PDF를 생성했다. 5번 PDF{proofs[0]['pages']}쪽,6번 PDF{proofs[1]['pages']}쪽으로 최종{sum(x['pages'] for x in proofs)}쪽을 실제 렌더로 확인했다. 본문 추출·사진 그리기 순서·문의 링크·원본 이미지 바이트를 대조했다. 패키지 검사기는 PDF를 새로 렌더하지 않고 검토한 파일의 해시를 대조한다.

[정적 패키지 검사](시공이야기_패키지검사.json)는 이 보고서를 추가하기 전 실행 기록이다. 이후 SHA256 목록·ZIP CRC·폴더와의 전 파일 일치를 확인하고 ZIP만 별도 임시폴더에 풀어 패키지 검사기를 실행한다. 최종 결과는 제작 폴더 검증/최종패키지_검증.json에 남긴다.

---

# 이전 단계의 보존 기록

'''
f=p/'검토/독립성_검토결과.md';f.write_text(report+f.read_text())
manifest=p/'검토/파일목록_SHA256.json';files={f.relative_to(p).as_posix():digest(f) for f in sorted(p.rglob('*')) if f.is_file() and f!=manifest}
manifest.write_text(json.dumps({'date':'2026-12-06','revision':'시공이야기 보완','scope':'자기 자신 제외 최신 패키지 전체 파일','files':files},ensure_ascii=False,indent=2))
target=base/'목줄_test.zip';build=base/'.목줄_test.narrative.build.zip';oldhash=digest(target);assert oldhash==digest(backup/'목줄_test_수정전.zip')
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
 with tempfile.TemporaryDirectory(prefix='lucidwrap_narrative_zip_',dir='/private/tmp') as td:
  z.extractall(td);run=subprocess.run([sys.executable,str(Path(td)/p.name/'검토/validate_package.py')],capture_output=True,text=True);assert run.returncode==0,run.stdout+run.stderr
  isolated=json.loads(run.stdout);assert isolated['ok']
os.replace(build,target)
for f in (r/'개정가이드').iterdir():assert f.read_bytes()==(b/f.name).read_bytes()==(p/f.name).read_bytes()
originals=json.loads((b/'사진흐름_간결화_2026-12-05/검증/원본_SHA256_수정전.json').read_text())
assert all((base/name).is_file() and digest(base/name)==h for name,h in originals.items())
(r/'검증/원본보존_검증.json').write_text(json.dumps({'date':'2026-12-06','files_checked':len(originals),'all_unchanged':True},ensure_ascii=False,indent=2))
record={'date':'2026-12-06','revision':'시공 이야기 보완','zip_file':'목줄_test.zip','archive_bytes':target.stat().st_size,'archive_sha256':digest(target),'zip_crc':'passed','zip_files_equal_to_folder':True,'isolated_zip_validation':isolated,'guides_synchronized':len(list((r/'개정가이드').iterdir())),'prior_archive_preserved':True,'prior_archive_sha256':oldhash,'original_files_unchanged':len(originals),'actual_new_chat_test':False,'reviewed_pdf_pages':sum(x['pages'] for x in proofs),'pdf_records':proofs,'body_revision_metrics':metrics}
(r/'검증/최종패키지_검증.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
for name in ['prepare','build','deploy','finalize']:shutil.copy2('/private/tmp/lucid_narrative_'+name+'.py',r/(name+'.py'))
print(json.dumps({'zip':str(target),'bytes':target.stat().st_size,'files':len(allfiles),'crc':'passed','isolated_ok':isolated['ok'],'pages_reviewed':record['reviewed_pdf_pages'],'originals_unchanged':len(originals)},ensure_ascii=False))
