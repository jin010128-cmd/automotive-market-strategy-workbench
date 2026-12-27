"""Conservative stage normalization and article metadata; no promotion to SOP."""
import re, datetime, json
from run import STAGE_TOPIC, DOMAINS
ALIASES={'POC验证':'技术展示','POC验证完成':'技术展示','已完成POC验证':'技术展示','产品发布':'技术展示','产品展示':'技术展示','概念验证':'技术展示','项目定点':'订单披露','获得订单':'订单披露','已量产':'实际量产'}
TOPICS={t for ts in STAGE_TOPIC.values() for t in ts}
def schema():
 def s(enum=None):return {'type':'string',**({'enum':sorted(enum)} if enum else {})}
 fields={'company':s(),'product':s(),'domain':s(DOMAINS),'stage':s(STAGE_TOPIC),'evidence':s(),'follow_up':s()}
 props={'relevant':{'type':'boolean'},'topic':s(TOPICS),'event':{'type':'object','properties':fields,'required':list(fields),'additionalProperties':False},'impact':s(),'action':s()}
 return {'type':'object','properties':props,'required':list(props),'additionalProperties':False}
def normalize(result,body):
 e=result['event'];stage=e.get('stage');e['stage']=ALIASES.get(stage,stage)
 if e['stage']=='实际量产' and not re.search(r'已(?:正式|实现)?量产|进入量产应用|开始量产|已批量交付|已投入量产',e.get('evidence','')):raise ValueError('实际量产缺少明确原文证据')
 if e['stage']=='实际量产' and re.search(r'尚未|未量产|预计|计划|面向量产|具备量产',e.get('evidence','')):raise ValueError('量产证据含计划或否定表述')
 if stage in ALIASES and e['stage']=='技术展示' and result.get('topic') in ('POC验证','概念验证','POC验证完成'):result['topic']='产品展示'
 return result
def poc(body):
 m=re.search(r'[^。！？\n]{0,90}(?:已完成|完成了|已经完成)\s*(?:了)?\s*(?:POC|PoC|概念验证)[^。！？\n]{0,90}',body,re.I)
 return {'status':'已完成POC验证','evidence':m.group(0).strip()} if m and not re.search(r'尚未|未完成|计划|预计',m.group(0)) else {'status':'未确认','evidence':''}
def date(body):
 m=re.search(r'(?:发布时间|发布日期|Published(?: on)?|Publication date)\s*[:：]?\s*(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})',body,re.I)
 if m:
  try:return datetime.date(*map(int,m.groups())).isoformat()
  except ValueError:pass
 return None
def clean_body(body):
 body=re.sub(r'\s+',' ',body).strip()
 m=re.search(r'(?:发布时间|发布日期)\s*[:：]?\s*\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}',body)
 if m:body=body[m.start():]
 body=re.split(r'上一篇\s*[:：]|下一篇\s*[:：]|新闻推荐|全国服务热线|COOKIES 我们的网站',body,maxsplit=1)[0]
 return body.strip()[:12000]
