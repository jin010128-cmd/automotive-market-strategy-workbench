"""One-click local regeneration; source inputs remain untouched."""
from pathlib import Path
import sys,subprocess,json,base64,mimetypes
P=Path(__file__).resolve().parent
def main():
    from bootstrap import initialize
    initialize()
    try: import fitz
    except ImportError:
        raise SystemExit("缺少PDF依赖，请先执行 python -m pip install -r requirements.txt")
    subprocess.run([sys.executable,str(P/'workbench.py')],cwd=P,check=True)
    subprocess.run([sys.executable,str(P/'export_reports.py')],cwd=P,check=True)
    import intelligence
    intelligence.weekly()
    d=P/'deliverables'
    paths={'excel':d/'自动更新_市场战略工作簿.xlsx','pdf':d/'自动更新_竞争情报决策简报.pdf','sop':d/'市场战略决策简报与工作流SOP.pdf','csv':d/'competitor_tracker.csv','weekly':d/'weekly_brief.md','prompt':P/'prompt.md','review':P/'data/review_log.csv','digest':d/'本周情报处理周报.md'}
    files={k:{'name':v.name,'mime':mimetypes.guess_type(v.name)[0] or 'application/octet-stream','b64':base64.b64encode(v.read_bytes()).decode('ascii')} for k,v in paths.items()}
    page=d/'汽车电子市场战略与AI竞争情报工作台.html'
    page.write_text(page.read_text(encoding='utf-8').replace('/*ARTIFACTS*/{}/*END_ARTIFACTS*/',json.dumps(files,ensure_ascii=False)),encoding='utf-8')
    print('全部交付物已生成，请打开 deliverables 文件夹。')
if __name__=='__main__':main()
