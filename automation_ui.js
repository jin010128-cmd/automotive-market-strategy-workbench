let A=D.automation;
const local=!!localConfig;
const formData=f=>Object.fromEntries(new FormData(f).entries());
function autoMessage(section,msg){$(section).textContent=msg}
async function api(endpoint,data={}){if(!local)throw Error('静态预览：请启动本地工作台');let r=await fetch('/api/'+endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...data,token:localConfig.token})});let o=await r.json();if(!o.ok)throw Error(o.message);return o.data}
async function action(section,btn,fn){btn.disabled=true;autoMessage(section,'处理中，请稍候…');try{let result=await fn();await refresh();autoMessage(section,typeof result==='string'?result:'完成；请查看日志与候选箱。')}catch(e){autoMessage(section,'未完成：'+e.message);try{await refresh()}catch(_){}}finally{btn.disabled=!local}}
function renderAutomation(){
 $('monitorList').innerHTML=A.monitors.map(m=>'<label class="tile"><input type="checkbox" name="monitor" value="'+esc(m.id)+'" checked> <b>'+esc(m.name)+'</b><div class="small"><a target="_blank" rel="noopener" href="'+esc(m.feed||m.url)+'">官方新闻入口</a></div></label>').join('');
 let curr=$('candidateFilter').value;
 let rows=A.inbox.filter(r=>!curr||r.state===curr);
 $('candidateRows').innerHTML=rows.map(x=>'<tr><td>'+esc(x.company)+'</td><td class="wide"><a target="_blank" rel="noopener" href="'+esc(x.url)+'">'+esc(x.title)+'</a><br><span class="small">'+esc(x.origin)+'<br>公告日期 '+esc(x.date||'待核')+'</span></td><td>'+esc(x.found_at.slice(0,10))+'<br>'+esc(x.state)+' '+esc(x.detail)+'</td><td>'+(x.state==='待筛选'?'<button data-candidate="'+esc(x.id)+'" class="live">筛选</button>':'—')+'</td></tr>').join('')||'<tr><td colspan="4">暂无匹配候选</td></tr>';
 document.querySelectorAll('[data-candidate]').forEach(b=>b.onclick=()=>selectCandidate(b.dataset.candidate));
 $('collectLogs').innerHTML=A.logs.slice().reverse().map(x=>'<tr><td>'+esc(x.time)+'</td><td>'+esc(x.company)+'</td><td>'+esc(x.status)+'</td><td>'+esc(x.found)+' / '+esc(x.new)+'</td></tr>').join('')||'<tr><td colspan="4">尚无真实采集请求记录</td></tr>';
 $('collectStats').innerHTML=metrics([['待筛选',A.inbox.filter(x=>x.state==='待筛选').length,'候选非事实'],['已入库',A.inbox.filter(x=>x.state==='已入来源库').length,'人工筛选'],['采集日志',A.logs.length,'最近24次企业请求'],['待提取',A.sources.filter(x=>!A.event_ids.includes(x.source_id)).length,'来源已存在但未结构化']]);
 let f=$('reviewSource'),v=f.value;f.innerHTML='<option value="">请选择</option>'+A.sources.filter(x=>A.event_ids.includes(x.source_id)).map(x=>'<option value="'+esc(x.source_id)+'">'+esc(x.source_id+' '+x.publisher)+'</option>').join('');if([...f.options].some(o=>o.value===v))f.value=v;
 renderModels();
 if(typeof pipelineView==='function')pipelineView();
 $('scheduleForm').elements.provider.value=A.settings.provider||'deepseek';$('scheduleForm').elements.hours.value=A.settings.hours||24;$('scheduleForm').elements.enabled.checked=!!A.settings.enabled;$('scheduleForm').elements.api.checked=!!A.settings.api;
 $('scheduleInfo').textContent=A.settings.enabled?'下次尝试：'+new Date(A.settings.next*1000).toLocaleString():'定时任务未启用。';if(A.schedule_error?.error)$('scheduleInfo').textContent+=' 最近异常：'+A.schedule_error.error;
 $('promptText').value=D.prompt+'\n\n以下是当前来源JSON：\n'+JSON.stringify(A.sources,null,2);
 if(!local)document.querySelectorAll('.live').forEach(x=>x.disabled=true);
}
function selectCandidate(id){const x=A.inbox.find(r=>r.id===id);if(!x)return;const f=$('curateForm');f.reset();f.elements.id.value=id;f.elements.date.value=x.date||'';f.elements.note.value=(A.drafts?.[id]?.body||'').slice(0,3000);$('curateTarget').textContent=x.company+' | '+x.title+' | 请打开列表中的原文';$('curatePanel').scrollIntoView({behavior:'smooth'})}
async function refresh(){if(local)A=await api('state');renderAutomation()}
$('collectNow').onclick=e=>action('autoStatus',e.currentTarget,async()=>{const ids=[...document.querySelectorAll('[name=monitor]:checked')].map(x=>x.value);if(!ids.length)throw Error('至少选择一家企业');let a=await api('collect',{ids});return a.map(x=>x.company+'：'+x.status+'，新增 '+x.new).join('\n')});
$('refreshState').onclick=e=>action('autoStatus',e.currentTarget,async()=>{await refresh();return '状态已刷新'});
$('candidateFilter').onchange=renderAutomation;
$('manualForm').onsubmit=e=>{e.preventDefault();let f=e.currentTarget;action('autoStatus',f.querySelector('button'),async()=>{let r=await api('add',formData(f));f.reset();return r})};
$('curateForm').onsubmit=e=>{e.preventDefault();let f=e.currentTarget;action('autoStatus',f.querySelector('button'),async()=>{if(!f.elements.id.value)throw Error('请先选择候选');let r=await api('disposition',{...formData(f),decision:'accept'});f.reset();$('curateTarget').textContent='已入库，下一步进入结构化提取';return r})};
$('rejectCandidate').onclick=e=>action('autoStatus',e.currentTarget,async()=>{let f=$('curateForm');if(!f.elements.id.value)throw Error('请先选择候选');let r=await api('disposition',{id:f.elements.id.value,decision:'reject',detail:f.elements.note.value});f.reset();return r});
$('importJson').onclick=e=>action('reviewStatus',e.currentTarget,async()=>api('import',{rows:JSON.parse($('jsonInput').value)}));
$('callDeepseek').onclick=e=>action('reviewStatus',e.currentTarget,async()=>api('model-extract',{provider:$('provider').value,consent:$('apiConsent').checked}));
$('reviewForm').onsubmit=e=>{e.preventDefault();let f=e.currentTarget;action('reviewStatus',f.querySelector('button'),async()=>api('review',formData(f)))};
$('scheduleForm').onsubmit=e=>{e.preventDefault();let f=e.currentTarget;action('reviewStatus',f.querySelector('button'),async()=>api('schedule',{provider:f.elements.provider.value,hours:f.elements.hours.value,enabled:f.elements.enabled.checked,api:f.elements.api.checked,consent:f.elements.consent.checked}))};
function renderModels(){const p=$('provider').value,m=A.providers?.[p];const msg=(m?.model||p)+' · '+(local?(m?.available?'已检测到密钥（尚未证明连接成功）':'未检测到密钥'):'静态预览，需启动本地服务');$('modelStatus').textContent=msg;$('apiState').textContent=msg;$('apiLogs').textContent=(A.api_calls||[]).slice().reverse().map(x=>JSON.stringify(x)).join('\n')||'暂无调用记录';}
$('provider').onchange=renderModels;
$('testModel').onclick=e=>action('modelTestStatus',e.currentTarget,async()=>api('model-test',{provider:$('provider').value,consent:$('testConsent').checked}));
renderAutomation();autoMessage('autoStatus',local?'本地模式，点击采集选中企业开始。':'静态展示，只读预置候选；启动本地项目后可采集和录入。');autoMessage('reviewStatus',local?'待操作。':'静态展示模式，操作按钮已禁用。');if(local)refresh().catch(e=>autoMessage('autoStatus',e.message));

function pipelineView(){let r=A.pipeline_last||{};if(r.time)$('pipelineStatus').textContent=JSON.stringify(r,null,2);$('pipelineDrafts').innerHTML=Object.values(A.drafts||{}).map(x=>'<details><summary>'+esc(x.title)+' | '+esc(x.status)+' '+esc(x.source_id||'')+'</summary><p>'+esc(x.reason||'')+'</p><p>发布日期：'+esc(x.date||'待核')+' | POC：'+esc(x.poc?.status||'未确认')+'</p><p>'+esc(x.poc?.evidence||'')+'</p><p>字段预览：'+esc(JSON.stringify(x.output_preview||{}))+'</p><p>自动纠错次数：'+esc(String(x.retry_count||0))+'</p>'+((local&&x.status!=='已提取')?'<button class="live" data-retry="'+esc(x.id)+'">单条重试</button>':'')+'<p>AI商业影响草稿：'+esc(x.impact||'')+'</p><p>AI行动草稿：'+esc(x.action||'')+'</p><p>'+esc(x.body||'')+'</p></details>').join('')||'暂无草稿';document.querySelectorAll('[data-retry]').forEach(b=>b.onclick=()=>action('pipelineStatus',b,async()=>{let r=await api('pipeline',{candidate_id:b.dataset.retry,provider:$('provider').value,theme:$('pipelineTheme').value,limit:1,collect:false,api:$('pipelineAI').checked,consent:$('pipelineConsent').checked});return JSON.stringify(r,null,2)}));}
$('pipelineRun').onclick=e=>action('pipelineStatus',e.currentTarget,async()=>{let r=await api('pipeline',{provider:$('provider').value,theme:$('pipelineTheme').value,limit:+$('pipelineLimit').value,collect:$('pipelineCollect').checked,api:$('pipelineAI').checked,consent:$('pipelineConsent').checked});pipelineView();return JSON.stringify(r,null,2)});pipelineView();if(local)refresh().then(pipelineView).catch(()=>{});
