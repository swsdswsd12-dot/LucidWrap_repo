from pathlib import Path
import re,json,shutil,io,html,hashlib,subprocess,sys,collections
from PIL import Image as PILImage,ImageOps
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader
R=Path(__file__).resolve().parent
BASE=R.parent.parent
OUT=R/'output';(OUT/'pdf').mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont('Korean','/System/Library/Fonts/Supplemental/AppleGothic.ttf'))
body_style=ParagraphStyle('body',fontName='Korean',fontSize=11,leading=18,alignment=TA_CENTER,wordWrap='CJK',textColor=colors.HexColor('#25232b'),spaceAfter=12)
title_style=ParagraphStyle('title',parent=body_style,fontSize=17,leading=26,spaceAfter=24,keepWithNext=True)
class WholeParagraph(Paragraph):
    def split(self,availWidth,availHeight):return []
PHOTO=re.compile(r'^\[사진:\s*(.*?)\]$')
LINK=re.compile(r'^\[([^]]+)\]\((https?://[^)]+)\)$')
def norm(s):return re.sub(r'\s+','',s)
summary=[]
for case in ([int(v) for v in sys.argv[1:]] or [5,6]):
    src=R/str(case)/f'case{case}_개선초안.md'
    full=src.read_text();body=full.split('[본문 시작]',1)[1].split('[본문 끝]',1)[0].strip()
    blocks=[]
    for idx,chunk in enumerate(re.split(r'\n\s*\n',body)):
        chunk=chunk.strip()
        if not chunk:continue
        m=PHOTO.fullmatch(chunk);link=LINK.fullmatch(chunk)
        if m:blocks.append({'type':'image','filename':m.group(1)})
        elif link:blocks.append({'type':'link','text':link.group(1),'url':link.group(2)})
        else:blocks.append({'type':'title' if idx==0 else 'paragraph','text':chunk})
    d=OUT/str(case);(d/'image').mkdir(parents=True,exist_ok=True)
    images=[b['filename'] for b in blocks if b['type']=='image']
    for name in images:
        original=BASE/str(case)/'image'/name;assert original.is_file(),name;shutil.copy2(original,d/'image'/name)
    (d/'게시용본문.txt').write_text(body+'\n')
    (d/'초안전체.md').write_text(full.replace(str(BASE/str(case)/'image')+'/', 'image/'))
    shutil.copy2(BASE/str(case)/'description.txt',d/'description.txt')
    data={'case':case,'kind':'과거 작업의 개선 예시. 새 작업 자료가 아님.','body_source':'초안전체.md의 ③ 게시용 본문','blocks':blocks,'photo_order':images,'photo_reuse':[{'filename':name,'positions':[k+1 for k,n in enumerate(images) if n==name],'reason':'시공 전 소개와 마지막 동일 차량 전후 비교에 의도적으로 재사용'} for name,count in collections.Counter(images).items() if count>1],'original_photo_bytes_preserved':True}
    (d/'작성자료.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    pieces=[]
    story=[];drawn=[]
    class TrackedImage(Image):
        def draw(self):
            drawn.append({'filename':self.source_filename,'page':self.canv.getPageNumber()});super().draw()
    def imageflow(name,maxw,maxh):
        im=ImageOps.exif_transpose(PILImage.open(d/'image'/name)).convert('RGB');im.thumbnail((2000,2000));w,h=im.size;ratio=min(maxw/w,maxh/h)
        buf=io.BytesIO();im.save(buf,format='JPEG',quality=92);buf.seek(0)
        f=TrackedImage(buf,width=w*ratio,height=h*ratio);f.source_filename=name;f.hAlign='CENTER';return f
    i=0
    while i<len(blocks):
        block=blocks[i]
        if block['type']=='image':
            group=[]
            while i<len(blocks) and blocks[i]['type']=='image':group.append(blocks[i]['filename']);i+=1
            pieces.append('<div class="photos">'+''.join('<img src="image/'+html.escape(n,quote=True)+'" alt="'+html.escape(n,quote=True)+'">' for n in group)+'</div>')
            photo_flows=[]
            for j in range(0,len(group),2):
                pair=group[j:j+2]
                if len(pair)==1:
                    maxh=300 if pair[0] in [images[0],images[-1]] else 230
                    obj=imageflow(pair[0],480,maxh)
                else:
                    obj=Table([[imageflow(n,234,224) for n in pair]],colWidths=[244,244]);obj.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ALIGN',(0,0),(-1,-1),'CENTER'),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0)]))
                photo_flows.extend([obj,Spacer(1,17)])
            group_obj=Table([[f] for f in photo_flows],colWidths=[488]);group_obj.setStyle(TableStyle([('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0),('ALIGN',(0,0),(-1,-1),'CENTER')]));group_obj.is_photo_block=True
            story.append(group_obj)
            continue
        if block['type']=='link':
            q='<a href="'+html.escape(block['url'],quote=True)+'" color="#624783">'+html.escape(block['text'])+'</a>'
            pieces.append('<p><a href="'+html.escape(block['url'],quote=True)+'">'+html.escape(block['text'])+'</a></p>')
        else:
            q=html.escape(block['text']).replace('\n','<br/>');tag='h1' if block['type']=='title' else 'p';pieces.append('<'+tag+'>'+q+'</'+tag+'>')
        if block['type']=='title' and case==5:q=q.replace(', ', ',<br/>', 1)
        para=WholeParagraph(q,title_style if block['type']=='title' else body_style)
        if block.get('text','').startswith('실내에서는'):para.keepWithNext=True
        story.append(para);i+=1
    htmltext='<!doctype html><html lang="ko"><meta charset="utf-8"><title>'+html.escape(blocks[0]['text'])+'</title><style>body{max-width:900px;margin:50px auto;padding:0 24px;font-family:"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:#25232b;text-align:center;line-height:1.9}h1{font-size:27px;margin:0 0 38px}p{font-size:18px;margin:24px 0}.photos{display:flex;gap:12px;justify-content:center;align-items:center;margin:30px 0}.photos img{max-width:100%;height:auto;min-width:0;object-fit:contain}.photos img:not(:only-child){max-width:calc(50% - 6px)}a{color:#624783}@media(max-width:600px){body{padding:0 14px}.photos{gap:8px}.photos img:not(:only-child){max-width:calc(50% - 4px)}}</style><main>'+''.join(pieces)+'</main></html>'
    (d/'이미지포함.html').write_text(htmltext)
    stem='5_벤츠S580_PPF재시공_AI지침적용' if case==5 else '6_BYD씨라이언7_무광PPF_문단사진보완'
    pdf=OUT/'pdf'/f'{stem}.pdf'
    def footer(canvas,doc):
        canvas.saveState();canvas.setFillColor(colors.HexColor('#8c8593'));canvas.setFont('Korean',8);canvas.drawCentredString(A4[0]/2,23,str(doc.page));canvas.restoreState()
    grouped=[];j=0
    while j<len(story):
        if getattr(story[j],'is_photo_block',False):
            end=j+1
            while end<len(story) and not getattr(story[end],'is_photo_block',False):end+=1
            grouped.append(KeepTogether(story[j:end]));j=end
        else:grouped.append(story[j]);j+=1
    story=grouped
    doc=SimpleDocTemplate(str(pdf),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=40,bottomMargin=42,title=blocks[0]['text'],author='루시드랩 스튜디오')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    assert [x['filename'] for x in drawn]==images
    reader=PdfReader(pdf)
    extracted='\n'.join('\n'.join(line for line in page.extract_text().splitlines() if not re.fullmatch(r'\s*\d+\s*',line)) for page in reader.pages)
    expected='\n'.join(b['text'] for b in blocks if b['type']!='image')
    if norm(expected)!=norm(extracted):
        (d/'PDF_추출검사.txt').write_text(extracted);raise AssertionError(f'{case}: PDF text mismatch')
    uris=[]
    for page in reader.pages:
        for ref in page.get('/Annots',[]):
            ann=ref.get_object();action=ann.get('/A',{});uri=action.get('/URI')
            if uri:uris.append(str(uri))
    for b in blocks:
        if b['type']=='link':assert b['url'] in uris
    render=R/'tmp/pdfs'/str(case);render.mkdir(parents=True,exist_ok=True)
    for old_page in render.glob('page-*.png'):old_page.unlink()
    subprocess.run(['pdftoppm','-scale-to','1400','-png',str(pdf),str(render/'page')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    verification={'case':case,'pages':len(reader.pages),'photo_count':len(images),'unique_photo_count':len(set(images)),'rendered_photo_order':drawn,'body_text_equal_after_layout_normalization':True,'links_preserved':True,'images_match_source_bytes':all(hashlib.sha256((d/'image'/n).read_bytes()).digest()==hashlib.sha256((BASE/str(case)/'image'/n).read_bytes()).digest() for n in images),'pdf_file':pdf.name,'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'visual_review':'pending'}
    (d/'출력검증.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2));summary.append(verification)
print(json.dumps([{k:v for k,v in x.items() if k!='rendered_photo_order'} for x in summary],ensure_ascii=False))
