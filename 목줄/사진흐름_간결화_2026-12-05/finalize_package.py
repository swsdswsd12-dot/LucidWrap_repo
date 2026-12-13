# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib,json,tempfile,subprocess,zipfile,os,sys,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'사진흐름_간결화_2026-12-05';backup=base/'백업/2026-12-05_사진흐름수정전'
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as stream:
  for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
proofs=[json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]]
proc=subprocess.run([sys.executable,str(p/'검토/validate_package.py'),'--skip-manifest'],capture_output=True,text=True)
assert proc.returncode==0,proc.stdout+proc.stderr
result=json.loads(proc.stdout);result.update({'date':'2026-12-05','actual_new_chat_test':False,'scope':'사진 흐름과 간결한 문체 개정 후 내부 경로·본문·사진·링크·검수 PDF 해시 검사'})
(p/'검토/사진흐름_패키지검사.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
report=f'''# 사진 흐름과 간결한 문체 개정 후 최신 검토

검토일: 2026-12-05. 이 절이 현재 개정의 검토이며 아래는 이전 단계의 보존 기록이다. 실제 새 채팅 생성 시험은 하지 않았다.

## 이번 변경

공정 사진 앞에 실제 시공 전 차량을 보여 주고 마지막에는 비슷한 구도의 전후 사진을 함께 배치했다. 5번의 전 사진은 범퍼 수리 후 PPF 재시공 전으로 한정한다. 6번은 외장 무광 PPF 적용 전후다. 사진 촬영 기록과 작업 연속 장면·원본 설명을 함께 대조했으며 파일 순서나 광택 하나로 전후를 정하지 않았다. 비교 사진의 촬영 조건 차이는 성능·색상 변화의 증거로 과장하지 않았다.

부위마다 설명을 요구하던 문구를 수정하고 핵심 작업 포인트만 선택해 설명하도록 했다. 사진만 또는 공통 짧은 설명으로 묶은 구간도 허용한다. 도입의 차량 애정·확인된 고객 이야기·상담 흐름은 유지한다. 일반 세차·관리 안내는 기본 구성에서 제외하고, 사실 검증·시공 구분·공식 근거와 실무 제안 구분은 유지했다.

## 출력 검토

5번은 고유 사진 {proofs[0]['unique_photo_count']}장·배치 {proofs[0]['photo_count']}회·PDF {proofs[0]['pages']}쪽, 6번은 고유 사진 {proofs[1]['unique_photo_count']}장·배치 {proofs[1]['photo_count']}회·PDF {proofs[1]['pages']}쪽이다. 도입의 전 사진을 마지막 비교에서 다시 쓰는 위치와 이유를 기록했다. 최종 PDF {sum(x['pages'] for x in proofs)}쪽 전체 렌더를 실제 열어 한글·사진·비교 순서·문단 연결·잘림을 확인했다. MD③·TXT·JSON·HTML과 PDF 본문·사진·링크가 일치하고 사진 파일 바이트는 원본과 같다.

표준 패키지 검사기는 PDF를 새로 렌더하지 않고 시각 검토한 파일의 해시와 현재 파일이 같은지 확인한다. 검사 기록을 읽은 일을 다음 채팅의 직접 시각 검토라고 말하지 않는다.

## 독립성 검사

[정적 검사 결과](사진흐름_패키지검사.json)는 이 보고서를 추가하기 전 실행 기록이다. 필수 파일·상대 경로·기존 사례·분석 근거·기술 출처·최신 예시 검사를 통과했다. SHA256 목록을 갱신하고 ZIP CRC 및 내부 전 파일을 폴더와 대조한다. ZIP만 독립 임시 폴더에 풀어 이전 대화·외부 파일·웹 없이 검사기를 실행한다. 제작 폴더의 최종패키지_검증.json에 최종 결과를 남긴다.

1~6 원본 파일은 수정 전후 SHA256을 대조한다. 이전 가이드·원고·ZIP은 수정 전 백업에 보존했다. 기술·매장·네이버 공식 정보의 기존 확인 날짜는 이번 편집일로 바꾸지 않았다.

---

# 이전 단계의 보존 기록

'''

f=p/'검토/독립성_검토결과.md';f.write_text(report+f.read_text())
manifest=p/'검토/파일목록_SHA256.json'
files={f.relative_to(p).as_posix():digest(f) for f in sorted(p.rglob('*')) if f.is_file() and f!=manifest}
manifest.write_text(json.dumps({'date':'2026-12-05','scope':'자기 자신을 제외한 최신 패키지 전체 파일','files':files},ensure_ascii=False,indent=2))
target=base/'목줄_test.zip';build=base/'.목줄_test.flow.build.zip';oldhash=digest(target)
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
 with tempfile.TemporaryDirectory(prefix='lucidwrap_flow_zip_',dir='/private/tmp') as td:
  z.extractall(td)
  run=subprocess.run([sys.executable,str(Path(td)/p.name/'검토/validate_package.py')],capture_output=True,text=True)
  assert run.returncode==0,run.stdout+run.stderr
  isolated=json.loads(run.stdout);assert isolated['ok']
os.replace(build,target)
for f in (r/'개정가이드').iterdir():
 assert f.read_bytes()==(b/f.name).read_bytes()==(p/f.name).read_bytes()
originals=json.loads((r/'검증/원본_SHA256_수정전.json').read_text())
assert all((base/name).is_file() and digest(base/name)==h for name,h in originals.items())
(r/'검증/원본보존_검증.json').write_text(json.dumps({'date':'2026-12-05','files_checked':len(originals),'all_unchanged':True},ensure_ascii=False,indent=2))
record={'date':'2026-12-05','zip_file':'목줄_test.zip','archive_bytes':target.stat().st_size,'archive_sha256':digest(target),'zip_crc':'passed','zip_files_equal_to_folder':True,'isolated_zip_validation':isolated,'guides_synchronized':len(list((r/'개정가이드').iterdir())),'prior_archive_preserved':True,'prior_archive_sha256':oldhash,'original_files_unchanged':len(originals),'actual_new_chat_test':False,'reviewed_pdf_pages':sum(x['pages'] for x in proofs),'pdf_records':proofs}
(r/'검증/최종패키지_검증.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
shutil.copy2('/private/tmp/lucid_flow_finalize.py',r/'finalize_package.py')
print(json.dumps({'zip':str(target),'bytes':target.stat().st_size,'files':len(allfiles),'crc':'passed','isolated_ok':isolated['ok'],'pages_reviewed':record['reviewed_pdf_pages']},ensure_ascii=False))
