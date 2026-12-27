"""Offline, repeatable evidence pipeline. AI extraction is imported, not called live."""
from pathlib import Path
import csv,json,html,argparse,datetime,collections
P=Path(__file__).parent
FIELDS=['source_id','company','product','domain','stage','evidence','customer','volume','price','follow_up']
STAGES={'产品范围','技术展示','道路测试','订单披露','实际量产'}
DOMAINS={'公司基线','智能网联','电动化','其他'}
STAGE_TOPIC={'产品范围':{'企业业务','产品页'},'技术展示':{'产品展示','产品发布'},'道路测试':{'道路测试'},'订单披露':{'项目订单','客户合同'},'实际量产':{'已量产'}}
def validate(sources,rows):
    by={s['source_id']:s for s in sources}; seen=set();ok=[];issues=[]
    for i,r in enumerate(rows,1):
        if not isinstance(r,dict): issues.append({'row':i,'source_id':'','reason':'row not object'});continue
        sid=r.get('source_id',''); errors=[]
        if not isinstance(sid,str):issues.append({'row':i,'source_id':'','reason':'invalid source_id'});continue
        s=by.get(sid)
        if set(r)!=set(FIELDS): errors.append('schema mismatch')
        if not s:errors.append('source missing')
        for k in ['company','product','domain','stage','evidence','follow_up']:
            if not isinstance(r.get(k),str) or not r[k].strip(): errors.append(k+' missing')
        if not isinstance(r.get('stage'),str) or r.get('stage') not in STAGES:errors.append('invalid stage')
        if not isinstance(r.get('domain'),str) or r.get('domain') not in DOMAINS:errors.append('invalid domain')
        if s:
            if not r.get('evidence') or not isinstance(r.get('evidence'),str) or r['evidence'] not in s['note']:errors.append('evidence not in curated note')
            if not isinstance(r.get('stage'),str) or s['topic'] not in STAGE_TOPIC.get(r.get('stage'),set()):errors.append('stage conflicts with source label')
            if not s['url'].startswith('https://'):errors.append('invalid URL')
            if s['date']:
                try:datetime.date.fromisoformat(s['date'])
                except ValueError:errors.append('invalid date')
        # Fixed pilot policy: these fields are not supported, never infer them.
        if any(r.get(k) is not None for k in ('customer','volume','price')):errors.append('unsupported customer/volume/price; review manually')
        if errors:issues.append({'row':i,'source_id':sid,'reason':'; '.join(errors)});continue
        key=(sid,r['company'],r['product'],r['stage'])
        if key in seen:issues.append({'row':i,'source_id':sid,'reason':'duplicate'});continue
        seen.add(key);ok.append({**r,'date':s['date'],'source_url':s['url'],'publisher':s['publisher'],'review_status':'待人工复核'})
    return ok,issues
def write_csv(path,rows,fields):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',default='data/ai_extract.json');ap.add_argument('--out',default='results');args=ap.parse_args()
    src=json.loads((P/'data/sources.json').read_text(encoding='utf-8'));rows=json.loads((P/args.input).read_text(encoding='utf-8'))
    if not isinstance(rows,list):raise ValueError('expected JSON array')
    ok,err=validate(src,rows);out=P/args.out;out.mkdir(exist_ok=True)
    write_csv(out/'events.csv',ok,FIELDS+['date','source_url','publisher','review_status']);write_csv(out/'review_queue.csv',err,['row','source_id','reason'])
    counts=collections.Counter(r['stage'] for r in ok); meta={'input':len(rows),'schema_pass':len(ok),'flagged':len(err),'manual_pending':len(ok),'dated':sum(r['date'] is not None for r in ok),'stage_counts':counts}
    (out/'qa.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 汽车产业竞争情报｜历史样本试运行','','本报告覆盖固定样本，不是本周实时监控。字段校验通过不代表事实已人工核验。','',f'输入 {len(rows)} 条；结构化通过 {len(ok)} 条；异常队列 {len(err)} 条；待人工复核 {len(ok)} 条。','', '## 样本观察']
    for r in sorted(ok,key=lambda r:r['date'] or '',reverse=True):
        lines+=['',f"### {r['company']} | {r['product']} | {r['stage']}",f"日期：{r['date'] or '未披露'}。证据摘要：{r['evidence']}。",f"待跟踪：{r['follow_up']}。 [来源]({r['source_url']})"]
    lines+=['','## 决策边界','订单披露不等于量产；产品范围不等于实际项目；量产计划不等于已量产。样本数量不是市场份额。所有记录需人工复核。']
    (out/'brief.md').write_text('\n'.join(lines),encoding='utf-8')
    template=(P/'dashboard_template.html').read_text(encoding='utf-8');payload=json.dumps({'rows':ok,'meta':meta,'errors':err},ensure_ascii=False).replace('<','\\u003c')
    (out/'dashboard.html').write_text(template.replace('__DATA__',payload),encoding='utf-8');print(json.dumps(meta,ensure_ascii=False))
if __name__=='__main__': main()
