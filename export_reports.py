"""Refresh the existing Excel template's two data tabs; generate a readable PDF from the same records.
No model API, no network, no spreadsheet library required for runtime Excel refresh."""
from pathlib import Path
import csv,json,zipfile,xml.etree.ElementTree as ET,copy,re,os,collections,datetime
P=Path(__file__).resolve().parent
D=P/'deliverables'
NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
ET.register_namespace('',NS); ET.register_namespace('r',R)
def q(k): return '{'+NS+'}'+k
def read():
    sources=json.loads((P/'data/sources.json').read_text(encoding='utf-8'))
    with (D/'competitor_tracker.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    with (P/'data/review_log.csv').open(encoding='utf-8-sig',newline='') as f: reviews={r['source_id']:r for r in csv.DictReader(f)}
    qa=json.loads((P/'results/qa.json').read_text(encoding='utf-8'))
    states={}
    for s in sources:
        x=reviews.get(s['source_id'],{}); valid=False
        try: valid=bool(x.get('reviewer','').strip() and x.get('review_note','').strip() and datetime.date.fromisoformat(x.get('review_date','')))
        except ValueError: pass
        status=x.get('review_status') if valid and x.get('review_status') in ('已核验','有冲突') else '待人工复核'
        states[s['source_id']]=(status,x.get('reviewer','') if valid else '',x.get('review_date','') if valid else '',x.get('review_note','') if valid else '')
    return sources,rows,states,qa

def fill_sheet(parts,index,rows,links=None):
    path=f'xl/worksheets/sheet{index}.xml'; sheet=ET.fromstring(parts[path]); data=sheet.find(q('sheetData'))
    sample=next(x for x in data if x.get('r')=='6')
    styles={re.match('[A-Z]+',c.get('r')).group():c.get('s','0') for c in sample}
    for old in list(data):
        if int(old.get('r'))>=6:data.remove(old)
    # Inline strings prevent formula injection from source text, regardless of leading '='.
    for n,row in enumerate(rows,6):
        rr=ET.SubElement(data,q('row'),{'r':str(n),'ht':'90','customHeight':'1'})
        for i,val in enumerate(row,1):
            col=chr(65+i);cell=ET.SubElement(rr,q('c'),{'r':col+str(n),'s':styles.get(col,'0'),'t':'inlineStr'})
            is_=ET.SubElement(cell,q('is')); t=ET.SubElement(is_,q('t')); t.text=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]','',str(val or ''))[:32767]
            if t.text!=t.text.strip():t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    last=max(6,5+len(rows));dim=sheet.find(q('dimension'))
    if dim is not None:dim.set('ref','A1:'+chr(65+len(rows[0]) if rows else (76 if index==4 else 74))+str(last))
    vals=sheet.find(q('dataValidations'))
    # Data tabs are regenerated snapshots, not editable sources; remove old status dropdowns to avoid conflicting manual edits.
    if vals is not None:sheet.remove(vals)
    if links is not None:
        existing=sheet.find(q('hyperlinks'))
        if existing is not None:sheet.remove(existing)
        rels=ET.Element('{'+PKG+'}Relationships')
        hs=ET.Element(q('hyperlinks'))
        for n,url in enumerate(links,6):
            if not url.startswith(('https://','http://')):continue
            rid='rId'+str(n)
            ET.SubElement(hs,q('hyperlink'),{'ref':'G'+str(n),'{'+R+'}id':rid})
            ET.SubElement(rels,'{'+PKG+'}Relationship',{'Id':rid,'Type':R+'/hyperlink','Target':url,'TargetMode':'External'})
        if len(hs):
            tags={'printOptions','pageMargins','pageSetup','headerFooter','drawing','legacyDrawing','extLst'}
            i=next((i for i,e in enumerate(sheet) if e.tag.split('}')[-1] in tags),len(sheet));sheet.insert(i,hs)
        parts[f'xl/worksheets/_rels/sheet{index}.xml.rels']=ET.tostring(rels,encoding='utf-8',xml_declaration=True)
    parts[path]=ET.tostring(sheet,encoding='utf-8',xml_declaration=True)

def make_xlsx(sources,rows,states,qa):
    # If a previous generated workbook exists, retain its three editable finance tabs, including the user's parameter changes.
    out=D/'自动更新_市场战略工作簿.xlsx'
    template=out if out.exists() else P/'templates/market_strategy.xlsx'
    with zipfile.ZipFile(template) as z: parts={n:z.read(n) for n in z.namelist()}
    tracker=[]
    for r in rows:
        tracker.append([r['source_id'],r['company'],r['product'],r['domain'],r['stage'],r['evidence'],r['impact'],r['action']+'；验证：'+r['gate'],r['priority'],r['role']+' / '+r['cadence'],r['review_status']])
    records=[]
    for s in sources:
        status,who,day,note=states[s['source_id']]
        records.append([s['source_id'],s['publisher'],s.get('date') or '未披露',s['topic'],s['note'],s['url'],status,' / '.join(v for v in [who,day] if v),note])
    fill_sheet(parts,4,tracker)
    # Update tracker final header to match its actual contents.
    p='xl/worksheets/sheet4.xml'; x=ET.fromstring(parts[p]);c=x.find(".//"+q('c')+"[@r='L5']")
    for child in list(c):c.remove(child)
    c.set('t','inlineStr');ET.SubElement(ET.SubElement(c,q('is')),q('t')).text='审核状态'
    parts[p]=ET.tostring(x,encoding='utf-8',xml_declaration=True)
    fill_sheet(parts,5,records,[s['url'] for s in sources])
    temp=out.with_suffix('.tmp')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as z:
        for n,d in parts.items():z.writestr(n,d)
    with zipfile.ZipFile(temp) as z:assert z.testzip() is None
    os.replace(temp,out)
    return out

def make_pdf(sources,rows,states,qa):
    import fitz
    doc=fitz.open(); font=fitz.Font('cjk'); buffer=font.buffer
    W,H=595.28,841.89;L,R=43,552; navy=(.09,.19,.27);gray=(.35,.43,.46);teal=(.02,.45,.46)
    pages=[]
    def page(title,subtitle):
        p=doc.new_page(width=W,height=H);p.insert_font(fontname='cjkdoc',fontbuffer=buffer)
        p.insert_text((L,39),'汽车电子市场战略与AI竞争情报',fontsize=10,fontname='cjkdoc',color=gray)
        p.insert_text((L,70),title,fontsize=20,fontname='cjkdoc',color=navy)
        p.insert_text((L,90),subtitle,fontsize=10,fontname='cjkdoc',color=gray)
        p.draw_line((L,104),(R,104),color=(.75,.82,.83),width=.7)
        pages.append(p);return p,125
    def wrap(s,size,width):
        lines=[];line=''
        for para in str(s).splitlines() or ['']:
            for ch in para:
                if line and font.text_length(line+ch,fontsize=size)>width:lines.append(line);line=ch
                else:line+=ch
            lines.append(line);line=''
        return lines
    def write(p,y,text,size=11.4,color=navy):
        for line in wrap(text,size,R-L):
            if y>775:raise ValueError('page overflow; shorten report entry')
            p.insert_text((L,y),line,fontsize=size,fontname='cjkdoc',color=color);y+=size*1.46
        return y+4
    stage=collections.Counter(r['stage'] for r in rows)
    status=collections.Counter(r['review_status'] for r in rows)
    priority=[r for r in rows if r.get('priority')=='P1']
    today=datetime.date.today().isoformat()
    p,y=page('市场战略决策简报',f'生成日期：{today}   |   固定来源样本，非实时周报')
    y=write(p,y,f"结构通过 {qa['schema_pass']}/{qa['input']} 条；异常 {qa['flagged']} 条；来源 {len(sources)} 条。",13,teal)
    y=write(p,y,f"事件审核：已核验 {status['已核验']} 条 / 待复核 {status['待人工复核']} 条 / 有冲突 {status['有冲突']} 条。")
    y=write(p,y,'证据阶段（事件记录数，不代表独立项目数或市场份额）',12,teal)
    for k in ['产品范围','技术展示','道路测试','订单披露','实际量产']:
        count=stage[k];p.insert_text((L,y),k,fontsize=11,fontname='cjkdoc',color=navy)
        p.draw_rect(fitz.Rect(L+104,y-9,R-25,y+3),color=None,fill=(.9,.93,.94))
        if count:p.draw_rect(fitz.Rect(L+104,y-9,L+104+(R-L-129)*count/max(len(rows),1),y+3),color=None,fill=teal)
        p.insert_text((R-16,y),str(count),fontsize=11,fontname='cjkdoc',color=navy);y+=25
    y+=5;y=write(p,y,f'优先跟踪：P1共 {len(priority)} 条（分析备注指定，非企业正式分级）',12,teal)
    # Include compact factual/action excerpts, full detail in appendix, no silent truncation of record population.
    for r in priority[:3]:
        label=f"{r['source_id']} {r['company']} / {r['product']}：{r['stage']}；{r['review_status']}"
        y=write(p,y,label,11.5)
        action=r['action']; y=write(p,y,'建议：'+(action[:100]+'…（详见后页）' if len(action)>100 else action),10.5,gray)
    if len(priority)>3:y=write(p,y,f'其余 {len(priority)-3} 条P1见后页。',10.5,gray)
    if not priority:y=write(p,y,'无P1记录；新增事项请先完成业务分级。',11)
    y=write(p,y,'决策边界：先核对原文与实际商业阶段，再与销售、技术、财务核实客户和成本。未披露不补猜；审核未通过不得作为已确认事实。',11,gray)
    for i,r in enumerate(sorted(rows,key=lambda a:(a.get('priority',''),a['source_id']))):
        p,y=page('情报记录与后续动作',f"{r['source_id']}  |  {r['company']}  |  {r.get('priority','待评估')}  |  {r['review_status']}")
        for name,value in [('产品 / 技术方向',r['product']+' / '+r['domain']),('公告日期 / 阶段',(r['date'] or '未披露')+' / '+r['stage']),('事实摘要（来源中文摘要，不是原文引语）',r['evidence']),('商业判断（分析备注）',r['impact']),('建议动作与验收条件',r['action']+'；'+r['gate']),('建议协作角色 / 跟踪频率',r['role']+' / '+r['cadence']),('信息来源',r['source_url']),('审核意见',r.get('review_note') or '未填写')]:
            # page continuation for unexpectedly long future inputs
            if y+45>730:p,y=page('情报记录（续）',r['source_id'])
            y=write(p,y,name,11,teal)
            for line in wrap(value,11.4,R-L):
                if y>750:p,y=page('情报记录（续）',r['source_id'])
                p.insert_text((L,y),line,fontsize=11.4,fontname='cjkdoc',color=navy);y+=16.6
            y+=9
    for i,p in enumerate(doc):
        p.draw_line((L,804),(R,804),color=(.75,.82,.83),width=.6)
        p.insert_text((L,821),'金婷 | 个人研究原型，非企业内部资料',fontsize=9,fontname='cjkdoc',color=gray)
        p.insert_text((R-45,821),f'{i+1}/{len(doc)}',fontsize=9,fontname='cjkdoc',color=gray)
    doc.subset_fonts()
    out=D/'自动更新_竞争情报决策简报.pdf';temp=out.with_suffix('.tmp')
    doc.save(temp,garbage=4,deflate=True);doc.close()
    os.replace(temp,out);return out

def main():
    records=read()
    x=make_xlsx(*records);p=make_pdf(*records)
    print('已更新:',x.name,p.name)
if __name__=='__main__':main()
