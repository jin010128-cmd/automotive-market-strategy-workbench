"""Provider adapter; credentials remain in environment, never in logs or HTML."""
import os,json,time,re
from urllib.request import Request,build_opener
from urllib.error import HTTPError,URLError
import intelligence as i
PROVIDERS={'gemini':('GEMINI_API_KEY','GEMINI_MODEL','gemini-2.5-flash','https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'),'deepseek':('DEEPSEEK_API_KEY','DEEPSEEK_MODEL','deepseek-chat','https://api.deepseek.com/chat/completions')}
def config(provider):
 if provider not in PROVIDERS:raise ValueError('未知模型供应商')
 keyvar,modelvar,default,url=PROVIDERS[provider];model=os.getenv(modelvar,default)
 if not re.fullmatch(r'[A-Za-z0-9._:/-]{1,120}',model):raise ValueError('模型名称格式无效')
 return os.getenv(keyvar),model,url
def status():return {p:{'available':bool(config(p)[0]),'model':config(p)[1]} for p in PROVIDERS}
def call(provider,messages,purpose,requester=None,max_tokens=4096,schema=None):
 key,model,url=config(provider);start=time.monotonic();log={'time':i.now(),'provider':provider,'model':model,'purpose':purpose,'status':'失败'}
 try:
  if not key:raise ValueError('未配置 '+PROVIDERS[provider][0])
  data={'model':model,'messages':messages,'response_format':{'type':'json_object'},'max_tokens':max_tokens,'stream':False}
  if schema and provider=='gemini':data['response_format']={'type':'json_schema','json_schema':{'name':'intelligence','schema':schema,'strict':True}}
  req=Request(url,data=json.dumps(data).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  with (requester or build_opener(i.NoRedirect()).open)(req,timeout=75) as resp:obj=json.loads(resp.read(500000))
  choice=obj['choices'][0]
  if choice.get('finish_reason')!='stop':raise ValueError('模型输出不完整')
  result=json.loads(choice['message']['content'])
  if not isinstance(result,dict):raise ValueError('模型未返回 JSON 对象')
  usage=obj.get('usage') or {};log.update(status='成功',tokens={k:usage[k] for k in ('prompt_tokens','completion_tokens','total_tokens') if isinstance(usage.get(k),int)})
  return result
 except HTTPError as e:
  log['error']='HTTP '+str(e.code);raise ValueError(log['error']+'；请检查密钥、模型、额度或区域权限') from None
 except (URLError,TimeoutError):
  log['error']='网络连接失败或超时';raise ValueError(log['error']) from None
 except Exception as e:
  log['error']='未配置密钥' if not key else '响应格式或调用异常';raise ValueError(log['error']+'；未保存模型结果') from None
 finally:
  log['duration_ms']=round((time.monotonic()-start)*1000)
  with i.LOCK:i.save('api_calls.json',(i.load('api_calls.json',[])+[log])[-500:])
def test(provider,consent,requester=None):
 if consent is not True:raise ValueError('请确认 API 调用授权及潜在费用')
 result=call(provider,[{'role':'user','content':'Return exactly this JSON object: {"ok": true}'}],'连接测试',requester,1024)
 if result.get('ok') is not True:raise ValueError('连接成功，但结构化输出测试未通过')
 return '连接与 JSON 输出测试通过：'+provider+' / '+config(provider)[1]
