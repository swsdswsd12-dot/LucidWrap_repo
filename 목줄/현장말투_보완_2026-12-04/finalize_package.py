# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib,json,tempfile,subprocess,zipfile,os,sys,shutil
base=Path('/Users/melonjul/Desktop/LucidWrap');b=base/'목줄';p=base/'목줄_test';r=b/'현장말투_보완_2026-12-04';backup=base/'백업/2026-12-04_현장말투수정전'
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as stream:
  for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
proofs=[json.loads((r/'output'/str(c)/'출력검증.json').read_text()) for c in [5,6]]
proc=subprocess.run([sys.executable,str(p/'검토/validate_package.py'),'--skip-manifest'],capture_output=True,text=True)
assert proc.returncode==0,proc.stdout+proc.stderr
result=json.loads(proc.stdout);result.update({'date':'2026-12-04','actual_new_chat_test':False,'scope':'현장 말투 개정 후 내부 경로·본문·사진·링크·검수 PDF 해시 검사'})
(p/'검토/현장말투_패키지검사.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
report=f'''# 현장 말투 보완 후 최신 검토

검토일: 2026-12-04. 이 절이 현재 개정의 검토다. 아래는 이전 단계의 보존 기록이며 최신 지침과 다른 옛 표현을 다시 적용하지 않는다. 실제 새 채팅에서 생성하는 시험은 하지 않았다.

## 적용 기준

사용자 요청에 따라 제품 적용 조건을 나열하는 문장과 차종·부위의 아름다움만 설명하는 긴 문단을 줄였다. 실제 필름 작업 사진에서는 그 부위의 모양 때문에 어디에 눈이 가는지, 어떤 모습으로 마무리하고 싶은지 현장에서 말하듯 설명한다. 결과 사진은 앞서 소개한 작업과 보이는 결과를 짧게 이어 준다. 도입의 차량 애정과 확인된 고객 이야기·상담 흐름은 유지한다. 구체 공법·검사 수행·제품 성능을 임의로 만들어 내지 않는다.

첫 세차·고압수·무광 세정 등 일반 사후관리 멘트를 기본 구성에서 제외한 기준도 유지한다. 기술자료의 관리 지식과 출처는 보존했다. 문체·사진·출력·검토 기준과 START_HERE·FIRST_MESSAGE·AGENTS를 함께 갱신했다. 상세 시공 관심사는 실제 작업 사진 옆에만 두되, 다른 사진에서 작업 이야기가 끊어지도록 요구하지 않는다. 사진 수·문장 수는 검색 노출 공식으로 고정하지 않는다.

## 실제 출력 검토

5번은 사진 {proofs[0]['photo_count']}장·PDF {proofs[0]['pages']}쪽, 6번은 사진 {proofs[1]['photo_count']}장·PDF {proofs[1]['pages']}쪽이다. 최종 {sum(x['pages'] for x in proofs)}쪽 전체 렌더를 실제 열어 글자·사진·문단 연결·잘림·쪽번호를 검토했다. MD③·TXT·JSON·HTML의 본문·사진·링크, PDF 추출문·이미지 그리기 순서·링크 주석을 대조했다. 선택 이미지 바이트는 원본과 같았다. 5번의 범퍼 하단 사진은 관련 작업 바로 뒤로 이동했고 관련 두 장은 묶었으며, 6번의 27장과 순서는 유지했다.

표준 패키지 검사기는 PDF 본문을 다시 추출하지 않고 시각 검토한 PDF 해시와 현재 파일이 같은지 확인한다. 다음 채팅이 이 검토 기록을 읽는 일을 직접 검토했다고 말하지 않는다.

## 독립성 검사

[정적 검사 결과](현장말투_패키지검사.json)는 이 최신 보고서를 추가하기 전의 실행 기록이다. 상대 경로·필수 파일·기존 사례·전체 분석 자료·기술 출처·최신 예시 검사를 통과했다. 본문 사진과 ④ 배치표 순서도 별도로 대조했다.

최종 SHA256 파일 목록을 생성하고 ZIP의 CRC·내부 경로·모든 파일 해시를 폴더와 대조한다. ZIP만 임시 폴더로 풀어 외부 원본·이전 대화·웹에 접근하지 않는 검사기를 실행한다. 제작 폴더의 최종패키지_검증.json에 최종 결과를 기록한다.

기존 1~6 원본은 수정하지 않았다. 이전 원고·가이드·ZIP은 수정 전 백업에 보존했다. 기존 매장·검색 안내와 기술 자료의 확인 날짜를 이번 편집일로 바꾸지 않았다.

---

# 이전 단계의 보존 기록

'''
f=p/'검토/독립성_검토결과.md';f.write_text(report+f.read_text())
manifest=p/'검토/파일목록_SHA256.json'
files={f.relative_to(p).as_posix():digest(f) for f in sorted(p.rglob('*')) if f.is_file() and f!=manifest}
manifest.write_text(json.dumps({'date':'2026-12-04','scope':'자기 자신을 제외한 최신 패키지 전체 파일','files':files},ensure_ascii=False,indent=2))
target=base/'목줄_test.zip';build=base/'.목줄_test.natural.build.zip';oldhash=digest(target)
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
 with tempfile.TemporaryDirectory(prefix='lucidwrap_natural_zip_',dir='/private/tmp') as td:
  z.extractall(td)
  run=subprocess.run([sys.executable,str(Path(td)/p.name/'검토/validate_package.py')],capture_output=True,text=True)
  assert run.returncode==0,run.stdout+run.stderr
  isolated=json.loads(run.stdout);assert isolated['ok']
os.replace(build,target)
for f in (r/'개정가이드').iterdir():
 assert f.read_bytes()==(b/f.name).read_bytes()==(p/f.name).read_bytes()
record={'date':'2026-12-04','zip_file':'목줄_test.zip','archive_bytes':target.stat().st_size,'archive_sha256':digest(target),'zip_crc':'passed','zip_files_equal_to_folder':True,'isolated_zip_validation':isolated,'guides_synchronized':len(list((r/'개정가이드').iterdir())),'prior_archive_preserved':True,'prior_archive_sha256':oldhash,'actual_new_chat_test':False,'reviewed_pdf_pages':sum(x['pages'] for x in proofs),'pdf_records':proofs}
(r/'검증/최종패키지_검증.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
shutil.copy2('/private/tmp/lucid_natural_finalize.py',r/'finalize_package.py')
print(json.dumps({'zip':str(target),'bytes':target.stat().st_size,'files':len(allfiles),'crc':'passed','isolated_ok':isolated['ok'],'pages_reviewed':record['reviewed_pdf_pages']},ensure_ascii=False))
