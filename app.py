"""Loopback-only research workbench. External requests require user consent where applicable."""
from http.server import ThreadingHTTPServer as HTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse,parse_qs,quote
import secrets,html,sys,subprocess,webbrowser,threading,mimetypes,json,argparse
import intelligence as intel
P=Path(__file__).resolve().parent
TOKEN=secrets.token_urlsafe(24)
FILES={
 'dashboard':P/'deliverables/汽车电子市场战略与AI竞争情报工作台.html',
 'excel':P/'deliverables/自动更新_市场战略工作簿.xlsx',
 'pdf':P/'deliverables/自动更新_竞争情报决策简报.pdf',
 'csv':P/'deliverables/competitor_tracker.csv',
 'weekly':P/'deliverables/weekly_brief.md',
 'prompt':P/'prompt.md',
 'review':P/'data/review_log.csv',
 'sop':P/'deliverables/市场战略决策简报与工作流SOP.pdf'
}
class Handler(BaseHTTPRequestHandler):
 def send(self,data,kind='text/html; charset=utf-8',status=200,headers=None):
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
  if headers:
   for k,v in headers.items():self.send_header(k,v)
  self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def homepage(self,msg=''):
  esc=html.escape; prompt=(P/'prompt.md').read_text(encoding='utf-8')+'\n\n以下是本批次来源JSON：\n'+(P/'data/sources.json').read_text(encoding='utf-8')
  names={'dashboard':'打开工作台','excel':'下载更新的 Excel','pdf':'下载更新的 PDF','csv':'下载情报 CSV','weekly':'下载周报文本','prompt':'下载 Prompt 文件','review':'下载审核日志副本','sop':'查看既有操作SOP'}
  items=''.join(f'<a class="file" href="/file/{k}">{v}<small>{esc(FILES[k].name)}</small></a>' for k,v in names.items())
  page="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>汽车电子市场战略 · 本地操作台</title><style>
*{box-sizing:border-box}body{margin:0;background:#f0f4f6;color:#193344;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}header{background:#102b39;color:#fff;padding:28px 5vw}h1{font-size:27px;margin:0}header p{color:#b8d0d3;margin:6px 0}main{max-width:1120px;margin:auto;padding:22px}section{background:white;border:1px solid #dce5e9;border-radius:10px;padding:22px;margin-bottom:16px}h2{font-size:19px;margin:0 0 12px}button{background:#087d80;border:0;color:white;border-radius:7px;font:inherit;font-weight:bold;padding:12px 19px;cursor:pointer}button.secondary{background:#e4efef;color:#126568}textarea{width:100%;min-height:260px;font:13px/1.6 monospace;padding:14px;border:1px solid #becfd3;border-radius:6px;color:#233b50}small{display:block;color:#607787;overflow-wrap:anywhere}.files{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px}.file{display:block;text-decoration:none;color:#087d80;border:1px solid #dce5e9;border-radius:7px;padding:12px}.note{padding:12px 15px;background:#e4f1ef;border-left:3px solid #087d80;white-space:pre-wrap;overflow-wrap:anywhere}.muted{color:#607787;font-size:13px}ol{padding-left:23px}button:disabled{opacity:.5}</style>
<header><h1>汽车电子市场战略 · 本地操作台</h1><p>公开资料原型 / 手动模型提取 / 一键同步交付物</p></header><main><section><h2>1. 准备模型输入</h2><p>将下面的提示词与来源JSON一起复制到公司获批的大模型。将模型返回的纯JSON数组保存到 data/ai_extract.json。人工校对来源与审核记录。</p><textarea id="prompt" readonly>__PROMPT__</textarea><p><button class="secondary" id="copy">复制 Prompt + 来源数据</button> <span class="muted" id="copystatus"></span></p></section>
<section><h2>2. 更新交付物</h2><p>从已保存的来源、AI结果、审核记录和战略备注生成最新 HTML、CSV、Markdown、Excel、PDF。原始模型假设与历史资料不会被自动改写。</p><form method="post" action="/generate" onsubmit="let b=this.querySelector('button');b.disabled=true;b.textContent='正在生成，请稍候…'"><input type="hidden" name="token" value="__TOKEN__"><button type="submit">一键生成 Excel + PDF + 工作台</button></form>__MSG__<p class="muted">请先关闭正在编辑的自动更新 Excel 文件，否则 Windows 可能阻止覆盖。生成的两张情报数据表是快照，修改请在JSON/CSV源文件中完成。</p></section>
<section><h2>3. 查看 / 下载交付物</h2><div class="files">__ITEMS__</div></section>
<section><h2>持续维护</h2><ol><li>更新 data/sources.json 的原始来源、发布日期、中文摘要。</li><li>用获批模型提取并更新 data/ai_extract.json；新条目在 data/strategy_notes.json 补充人工商业判断。</li><li>在 data/review_log.csv 记录人工复核，勿将格式通过冒充事实准确。</li><li>点击一键生成；自动更新Excel最后两张表及PDF情报简报，不同步商业模型假设或旧SOP。</li></ol><p class="muted">只在本机运行。不自动联网抓取、不调用模型API、不向外部发送资料。</p></section></main><script>
document.getElementById('copy').onclick=async()=>{const el=document.getElementById('prompt'),s=document.getElementById('copystatus');try{await navigator.clipboard.writeText(el.value);s.textContent='已复制'}catch(e){el.select();s.textContent='已选中文本，请按 Ctrl+C 或 Command+C 复制'}}
</script></html>"""
  page=page.replace('__PROMPT__',esc(prompt)).replace('__TOKEN__',TOKEN).replace('__MSG__','<p class="note">'+esc(msg)+'</p>' if msg else '').replace('__ITEMS__',items)
  self.send(page.encode())
 def valid_host(self):
  # Reject requests delivered via arbitrary DNS names (DNS rebinding).
  return self.headers.get('Host','') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
 def do_GET(self):
  if not self.valid_host():
   self.send(b'Forbidden','text/plain',403);return
  p=urlparse(self.path).path
  if p=='/':
   f=FILES['dashboard']
   if not f.exists():self.homepage('请先生成交付物。');return
   config={'token':TOKEN,'status':'已更新全部交付物。' if parse_qs(urlparse(self.path).query).get('updated') else ''}
   page=f.read_text(encoding='utf-8').replace('/*LOCAL_CONFIG*/null/*END_LOCAL_CONFIG*/',json.dumps(config,ensure_ascii=False))
   self.send(page.encode('utf-8'));return
  if p.startswith('/file/'):
   key=p.split('/')[-1]; f=FILES.get(key)
   if f and f.is_file():
    mime=mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
    heads={} if key in ('dashboard','pdf','sop') else {'Content-Disposition':"attachment; filename*=UTF-8''"+quote(f.name)}
    self.send(f.read_bytes(),mime+('; charset=utf-8' if mime.startswith('text/') else ''),headers=heads);return
  self.send(b'Not found','text/plain',404)
 def do_POST(self):
  if not self.valid_host():
   self.send(b'Forbidden','text/plain',403);return
  route=urlparse(self.path).path
  try:
   n=int(self.headers.get('Content-Length','0'))
   if n<1 or n>250000:raise ValueError('请求大小无效')
   raw=self.rfile.read(n).decode('utf-8')
   if 'application/json' in self.headers.get('Content-Type',''):
    d=json.loads(raw)
   else:d={k:v[0] for k,v in parse_qs(raw).items()}
   if d.get('token')!=TOKEN:self.send(b'Forbidden','text/plain',403);return
   with intel.LOCK:
    if route=='/api/state':out=intel.state()
    elif route=='/api/pipeline':
     import pipeline
     out=pipeline.execute(d)
    elif route=='/api/collect':out=intel.collect(d.get('ids',[]))
    elif route=='/api/add':intel.add_candidate(d);out='候选已保存'
    elif route=='/api/disposition':intel.disposition(d);out='处理完成'
    elif route=='/api/import':out='新增 '+str(intel.ingest(d.get('rows')))+' 条事件'
    elif route=='/api/review':intel.review(d);out='审核记录已保存'
    elif route=='/api/model-test':
     import model_api
     out=model_api.test(d.get('provider'),d.get('consent'))
    elif route=='/api/model-extract':out='新增 '+str(intel.extract_model(d.get('provider'),d.get('consent') is True))+' 条事件'
    elif route=='/api/deepseek':out='新增 '+str(intel.deepseek(d.get('consent') is True))+' 条事件'
    elif route=='/api/schedule':intel.schedule(d);out='定时设置已保存'
    elif route in ('/api/generate','/generate'):out=intel.generate()
    else:self.send(b'Not found','text/plain',404);return
   self.send(json.dumps({'ok':True,'data':out,'message':out if isinstance(out,str) else '完成'},ensure_ascii=False).encode(),'application/json; charset=utf-8')
  except Exception as e:
   self.send(json.dumps({'ok':False,'message':str(e)[:3500]},ensure_ascii=False).encode(),'application/json; charset=utf-8',400)
if __name__=='__main__':
 args=argparse.ArgumentParser(description='Local automotive market strategy workbench')
 args.add_argument('--port',type=int,default=0,help='Local port; default chooses a free port')
 args.add_argument('--no-browser',action='store_true',help='Do not launch the default browser')
 opts=args.parse_args()
 from bootstrap import initialize
 initialize()
 if not FILES['dashboard'].exists():
  subprocess.run([sys.executable,str(P/'generate_all.py')],cwd=P,check=True)
 server=HTTPServer(('127.0.0.1',opts.port),Handler);url=f'http://127.0.0.1:{server.server_port}/'
 print('本地操作台：',url,flush=True);print('关闭终端或 Ctrl+C 停止。',flush=True)
 threading.Thread(target=intel.scheduler,daemon=True).start()
 if not opts.no_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
 try:server.serve_forever()
 except KeyboardInterrupt:pass
 finally:server.server_close()
