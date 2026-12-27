from pathlib import Path
import json,csv,html,subprocess,sys
P=Path(__file__).parent
def main():
 subprocess.run([sys.executable,str(P/'run.py')],check=True)
 sources=json.loads((P/'data/sources.json').read_text(encoding='utf-8')); notes=json.loads((P/'data/strategy_notes.json').read_text(encoding='utf-8'))
 with (P/'results/events.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
 out=P/'deliverables';out.mkdir(exist_ok=True)
 qa=json.loads((P/'results/qa.json').read_text(encoding='utf-8'))
 joined=[{**r,**notes.get(r['source_id'],dict(impact='待分析',action='补充业务判断',role='待分配',priority='待评估',gate='人工复核',cadence='待定'))} for r in rows]
 # No status is promoted automatically. Review template preserved, so manual edits survive regeneration.
 review=P/'data/review_log.csv'
 if not review.exists():
  with review.open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(['source_id','review_status','reviewer','review_date','review_note'])
   for r in sources:w.writerow([r['source_id'],'待人工复核','','',''])
 with review.open(encoding='utf-8-sig') as f: reviews={r['source_id']:r for r in csv.DictReader(f)}
 # Keep existing review history and append only new sources.
 missing=[s['source_id'] for s in sources if s['source_id'] not in reviews]
 if missing:
  with review.open('a',encoding='utf-8',newline='') as f:
   w=csv.writer(f);w.writerows([[sid,'待人工复核','','',''] for sid in missing])
 from datetime import date
 for r in joined:
  rev=reviews.get(r['source_id'],{})
  # Verified requires actual reviewer, valid date and a note.
  try: valid=bool(rev.get('reviewer','').strip() and rev.get('review_note','').strip() and date.fromisoformat(rev.get('review_date','')))
  except ValueError:valid=False
  r['review_status']=rev.get('review_status') if valid and rev.get('review_status') in ('已核验','有冲突') else '待人工复核'
  r['review_note']=rev.get('review_note','') if valid else ''
 with (out/'competitor_tracker.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(joined[0]) if joined else ['source_id','company','product','domain','stage','date','evidence','impact','action','gate','priority','role','cadence','source_url','review_status','review_note']);w.writeheader();w.writerows(joined)
 import intelligence
 automation=intelligence.state();automation['api_available']=False
 for v in automation['providers'].values():v['available']=False
 automation['api_calls']=[]
 payload={'automation':automation,'prompt':(P/'prompt.md').read_text(encoding='utf-8'),'rows':joined,'sources':sources,'qa':qa,'model':json.loads((P/'model/assumptions.json').read_text(encoding='utf-8')),'ref':json.loads((P/'model/reference_results.json').read_text(encoding='utf-8'))}
 template=(P/'workbench_template.html').read_text(encoding='utf-8').replace('__AUTOMATION_UI__',(P/'automation_ui.html').read_text(encoding='utf-8')).replace('__AUTOMATION_JS__',(P/'automation_ui.js').read_text(encoding='utf-8'))
 (out/'汽车电子市场战略与AI竞争情报工作台.html').write_text(template.replace('__PAYLOAD__',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
 brief=['# 竞争情报回顾 | 历史样本，不是当周实时监测','',f"结构校验：{qa['schema_pass']}/{qa['input']}；待复核：{sum(r['review_status']=='待人工复核' for r in joined)}。", '']
 for r in sorted(joined,key=lambda r:r['priority']):
  brief += [f"## {r['priority']} {r['company']} / {r['product']} ({r['source_id']})",f"事实摘要：{r['evidence']}。阶段：{r['stage']}。状态：{r['review_status']}。",f"分析判断：{r['impact']}。",f"建议动作：{r['action']}。验证条件：{r['gate']}。建议角色：{r['role']}。频率：{r['cadence']}。",f"来源：{r['source_url']}",'']
 (out/'weekly_brief.md').write_text('\n'.join(brief),encoding='utf-8')
if __name__=='__main__':main()
