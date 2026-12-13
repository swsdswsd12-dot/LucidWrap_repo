from pathlib import Path
import hashlib,json,zipfile,tempfile,subprocess,sys,os,shutil
BASE=Path('/Users/melonjul/Desktop/LucidWrap');B=BASE/'목줄';P=BASE/'목줄_test';R=B/'AI초안검수_보완_2026-12-08';BACK=BASE/'백업/2026-12-08_AI초안검수수정전';S=Path('/private/tmp/lucid_ai_rules_2026-12-08')
names=json.loads((R/'수정파일목록.json').read_text())
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as stream:
  for part in iter(lambda:stream.read(1024*1024),b''):h.update(part)
 return h.hexdigest()
# Put the new mandatory guide in each file map as well as the introductory rule.
for n,a,z in [
 ('START_HERE.md','2. [시공 구분·사실 검증](03_시공구분과_사실검증.md): 혼합 금지와 근거의 한계.','2. [시공 구분·사실 검증](03_시공구분과_사실검증.md)과 [AI 초안 작성·검수](14_AI초안작성과검수_지침.md): 혼합 금지, 근거의 한계, 작성 메모와 경험·고유성 검토.'),
 ('00_시작안내.md','| [13 필름 기술 핵심 참조](13_필름기술_핵심참조.md) | 네 분야의 지식과 조건별 유지·보증·관리·제품 선택 |','| [13 필름 기술 핵심 참조](13_필름기술_핵심참조.md) | 네 분야의 지식과 조건별 유지·보증·관리·제품 선택 |\n| [14 AI 초안 작성·검수](14_AI초안작성과검수_지침.md) | 실제 작업 메모, 경험·사진 근거, 고유성·사실 검토와 수정 |'),
 ('PACKAGE_CONTENTS.md','13 필름 기술 핵심 참조가 작성 기준이다.','13 필름 기술 핵심 참조, 14 AI 초안 작성·검수가 작성 기준이다.')]:
 text=(B/n).read_text();assert a in text;text=text.replace(a,z)
 for root in [B,P,S,R/'개정파일']:(root/n).write_text(text)
for n in names:assert (B/n).read_bytes()==(P/n).read_bytes()==(R/'개정파일'/n).read_bytes()
proc=subprocess.run([sys.executable,str(P/'검토/validate_package.py'),'--skip-manifest'],capture_output=True,text=True);assert proc.returncode==0,proc.stdout+proc.stderr
result=json.loads(proc.stdout);result.update(date='2026-12-08',actual_new_chat_test=False,posting_test=False,search_or_filter_effect_test=False)
(P/'검토/AI작성_패키지검사.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
report='''# 2026-12-08 AI 초안 작성·검수 갱신 후 최신 검토

이 절이 최신 기록이며 아래는 이전 단계의 보존 기록이다.

## 확인한 변경과 범위

14를 필수 작성 기준에 추가하고 가이드·초안 절차·사실 근거표·입력 양식·검토표·새 채팅 시작 프롬프트를 일치시켰다. 사진·일반 기술에서 작업자의 실제 의도·감정을 만들 수 있던 허용을 직접 교체했다. 과거 전체 글은 선택 참고로 유지하며 매 작업 새 사진은 실제 확인한다.

네이버 블로그 제한 기준과 C-Rank·D.I.A. 안내는 브라우저의 펼쳐진 본문을 확인했다. 서치어드바이저 두 안내는 웹 도구로 본문을 확인했고 웹사이트용 참고로 구분했다. 확인 날짜·URL·범위는 [공식 확인 기록](AI작성_공식출처.json)에 있다. D.I.A.+ 내부 구현이나 필터 합격 공식을 확인한 것은 아니다.

기존5·6번 본문·PDF는 다시 작성하지 않았다. 예시 README와 여섯 부분 초안의 본문 밖에 미확인 작업자 감정·의도 문장을 현재 모범으로 사용하지 말라는 안내를 추가했다. 원본1~6과 기존 예시 사진·본문 TXT·HTML·PDF·데이터 파일은 그대로다.

## 검사 결과와 한계

필수 파일·상대 경로·기존 예시의 본문/사진/파일 대응 등 [정적 검사](AI작성_패키지검사.json)를 실행했다. 이는 새 가이드의 규칙과 파일 일관성 검토이며 실제 새 채팅 실행, 네이버 게시, 검색 노출·순위·필터 효과 시험을 하지 않았다. 기존 PDF는 바이트 보존을 확인했으며 이번에 다시 렌더링한 것으로 기록하지 않는다.

이 보고서를 반영한 뒤 SHA256 목록을 다시 만들고 ZIP CRC·폴더 파일과의 일치·별도 임시폴더에 ZIP만 푼 독립 검사를 수행한다. 최종 결과는 제작 기록의 검증/최종패키지_검증.json에 둔다. 이전 가이드·ZIP은 수정 전 백업으로 보존했다.

---

# 이전 검토 기록

'''
f=P/'검토/독립성_검토결과.md';f.write_text(report+f.read_text())
manifest=P/'검토/파일목록_SHA256.json';files={f.relative_to(P).as_posix():sha(f) for f in sorted(P.rglob('*')) if f.is_file() and f!=manifest}
manifest.write_text(json.dumps({'date':'2026-12-08','revision':'AI 초안 작성·검수 지침','scope':'자기 자신 제외 패키지 전체 파일','files':files},ensure_ascii=False,indent=2))
target=BASE/'목줄_test.zip';tmp=BASE/'.목줄_test.ai_rules.build.zip';prior=sha(target);assert prior==sha(BACK/'목줄_test_수정전.zip')
allfiles=sorted(f for f in P.rglob('*') if f.is_file())
with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in allfiles:z.write(f,Path(P.name)/f.relative_to(P))
print('ZIP generated',tmp.stat().st_size,flush=True)
with zipfile.ZipFile(tmp) as z:
 assert z.testzip() is None
 expected={str(Path(P.name)/f.relative_to(P)):sha(f) for f in allfiles};assert set(z.namelist())==set(expected)
 for name in z.namelist():
  assert not Path(name).is_absolute() and '..' not in Path(name).parts
  assert hashlib.sha256(z.read(name)).hexdigest()==expected[name]
 with tempfile.TemporaryDirectory(prefix='lucidwrap_ai_rules_zip_',dir='/private/tmp') as td:
  z.extractall(td);run=subprocess.run([sys.executable,str(Path(td)/P.name/'검토/validate_package.py')],capture_output=True,text=True);assert run.returncode==0,run.stdout+run.stderr
  isolated=json.loads(run.stdout);assert isolated['ok']
record=json.loads((R/'검증/보존대상_SHA256.json').read_text())
assert all(sha(BASE/n)==h for n,h in record['originals'].items())
assert all(sha(B/n)==h and sha(P/n)==h for n,h in record['prior_example_assets'].items())
os.replace(tmp,target)
final={'date':'2026-12-08','changed_guide_and_notice_files':names,'files_synchronized':len(names),'archive_bytes':target.stat().st_size,'archive_sha256':sha(target),'zip_crc':'passed','zip_matches_folder':True,'isolated_zip_validation':isolated,'originals_unchanged':len(record['originals']),'example_assets_unchanged':len(record['prior_example_assets']),'prior_archive_preserved':True,'actual_new_chat_test':False,'posting_test':False,'search_or_filter_effect_test':False,'new_pdf_render_test':False}
(R/'검증/최종패키지_검증.json').write_text(json.dumps(final,ensure_ascii=False,indent=2))
for name in ['build','deploy','finalize']:shutil.copy2('/private/tmp/lucid_ai_rules_'+name+'.py',R/(name+'.py'))
print(json.dumps({'zip':str(target),'bytes':target.stat().st_size,'files':len(allfiles),'crc':'passed','isolated_ok':isolated['ok'],'originals_unchanged':len(record['originals']),'example_assets_unchanged':len(record['prior_example_assets']),'synchronized':len(names)},ensure_ascii=False))
