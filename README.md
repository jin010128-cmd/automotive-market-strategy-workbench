# Automotive Market Strategy & AI Intelligence Workbench

> **项目导航 / Project lineage:** 本仓库为原综合工作台原型，聚焦流程整合与交付体验。更新后的专项案例：[竞争情报与证据管理](https://github.com/jin010128-cmd/automotive-competitive-intelligence)（公告、证据校验、用户验证）和[商业化与经营财务模型](https://github.com/jin010128-cmd/automotive-commercialization-business-case)（RFQ、项目组合、滚动预算）。原有三年现金代理 NPV 与新版五年情景模型口径不同，不可直接比较。仓库保留原型历史，不代表企业上线。
# 汽车电子市场战略与 AI 竞争情报工作台

**金婷 Jin Ting · 独立研究作品 / AI-assisted development**

A local-first research prototype for automotive suppliers: turning public announcements into traceable competitive intelligence, business hypotheses and reproducible management deliverables.

面向汽车电子供应商市场战略与商业分析场景的个人研究原型。重点不是让大模型直接写结论，而是将公开信息采集、阶段识别、证据校验、人工审核、商业测算与交付物生成串成一条可追溯的流程。

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Mode](https://img.shields.io/badge/Mode-local%20%2B%20offline%20demo-087D80)

## 在线查看 / Live demo



[![Live Demo](https://img.shields.io/badge/Live_Demo-在线交互工作台-087D80?style=for-the-badge&logo=github)](https://jin010128-cmd.github.io/automotive-market-strategy-workbench/)

**[点击进入在线交互工作台](https://jin010128-cmd.github.io/automotive-market-strategy-workbench/)**

无需安装软件或配置 API Key，即可体验竞争情报矩阵、商业机会测算、来源追踪及业务交付物下载。

在线版为公开历史样本演示；完整的 AI 自动采集、模型调用、人工审核及报告重新生成需在本地运行。

## Business questions / 业务问题

| Business question | 工作台如何支持 |
|---|---|
| 谁在推进何种产品？ | 按企业、产品、业务领域和证据阶段整理，附原文及日期 |
| 技术发布是否意味着已有订单？ | 将产品范围、技术展示、道路测试、订单披露、实际量产区分；POC 单独记录 |
| 一条新闻是否值得进一步行动？ | 事实证据与商业影响草稿分开；人工填写核查条件、责任角色和跟踪计划 |
| 方案能否成为有回报的业务？ | 独立测算目标车型池、适配、获配份额、爬坡、报价、成本、现金代理 NPV |
| 分析师如何减少重复工作？ | 双模型接口、批量流程、校验失败纠错、单条重试与导出交付 |

## Workflow / 数据流和人工控制

```mermaid
flowchart TD
  A[官方公开新闻入口 / 手工录入] --> B[候选箱: URL 去重]
  B --> C[正文采集与清洗 / 日期识别]
  C --> D[Gemini 或 DeepSeek 结构化提取]
  D --> E[Schema 枚举 + Python 证据校验]
  E -->|部分失败: 一次纠错| D
  E -->|仍失败或不相关| F[人工处理队列 / 单条重试]
  E -->|格式通过| G[待人工复核事件库]
  G --> H[确认事实 / 补商业判断与行动]
  H --> I[竞争矩阵 + Excel + PDF + 周报]
  J[独立商业假设] --> K[确定性现金流与敏感性计算]
  K --> I
```

**规则通过不等于事实正确。** 模型输出不能自行标记为已核验，POC 验证不等于实际量产，订单披露不等于已经交付。财务模型用确定公式计算，不由 LLM 直接产生结果。

## Demonstration / 建议演示顺序

1. **决策摘要** — 查看样本的证据阶段与核查重点。
2. **竞争情报库** — 在企业×证据阶段矩阵中点击非零单元格，查看具体来源。
3. **商业机会测算** — 修改获配份额或报价，观察 5×5 敏感性矩阵与现金代理 NPV。
4. **情报采集与 AI 工作流** — 本地运行后开启所需官方入口、模型和调用授权。
5. **审核与自动化** — 查看草稿、异常、POC状态；失败条目可单条重试；人工核验后再记录业务判断。
6. **交付中心** — 下载 Excel、PDF、CSV、Markdown 周报、审核记录和 SOP。

### Sample results / 历史样本结果

- 初始样本：9 条结构校验通过、9 条待人工复核；3 条产品范围、2 条技术展示、1 条道路测试、3 条订单披露。统计单位为来源/事件记录，非市场份额。
- 商业假设基准：目标车型池 30 万辆，适配率 70%、获配份额 40%，稳定供货 8.4 万套/年；首年报价 1,900 元、单位成本 1,450 元，三年现金代理 NPV 约 16.05 百万元。
- 下行情景约 -36.59 百万元。均为示范性假设，**不是企业报价、实际订单、企业盈利预测或投资建议**。
- 公开样本原文尚未全部人工核验，日期与来源沿用项目历史存档，不代表实时市场。

## Quick start / 本地快速启动

### Windows

解压后进入含 app.py 和 requirements.txt 的项目目录：

```cmd
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py --no-browser
```

复制 CMD 显示的 http://127.0.0.1:端口/ 到 Edge 或 Chrome 地址栏。首次启动自动初始化公开样本并生成完整交付物；不会覆盖已有本地数据。也可以双击 start_workbench.bat（启动前先安装依赖）。

### macOS / Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py --no-browser
```

### Optional model integration / 可选模型接入

只在处理允许发送的公开资料时配置，可使用自己的 Gemini 或 DeepSeek 账户。API 可能收费；密钥和模型名仅读取当前进程环境，不需要写入文件。

Windows CMD 示例（替换占位值，不要复制实际密钥至 GitHub 或截图）：

```cmd
set "GEMINI_API_KEY=YOUR_KEY"
set "GEMINI_MODEL=gemini-2.5-flash"
.venv\Scripts\python.exe app.py --no-browser
```

或设置 DEEPSEEK_API_KEY 与 DEEPSEEK_MODEL。macOS / Linux 使用 export。模型示例可能随服务商调整或账户区域而不可用，请改为自己账户支持的名称。项目不提供密钥，不自动读取 .env 文件。勾选授权并测试连接后再运行流水线；不配置模型也能操作手动审核和演示数据。

## Repository structure / 仓库结构

```text
app.py                   Local HTTP server + API routes
bootstrap.py             Initialize disposable local workspace
intelligence.py          Collection, deduplication, review, scheduling
pipeline.py              One-click orchestration and retry
model_api.py              Gemini / DeepSeek adapter and safe call logs
repair.py / run.py        Text cleaning, dates, POC, evidence validation
workbench*.html           Dashboard template and business model UI
automation_ui.*           Collection, extraction, review and pipeline UI
generate_all.py           Regenerate reports and dashboard
export_reports.py         Excel / PDF exports
model/                    Assumptions and reference scenario calculations
examples/data/            Versioned public sample (no personal runtime logs)
examples/                 Historic SOP and workbook templates
docs/index.html           GitHub Pages-ready offline demonstration
tests/                    Offline automated tests
tests/                    Offline test entry (CI workflow not present in this repository snapshot)
```

Runtime data/、deliverables/、results/、密钥和模型调用日志不纳入 Git。**勿将本地生成的 HTML 覆盖 docs/index.html 后直接公开**：本地 HTML 会包含最新来源、草稿和交付附件，应确认全部内容可公开后才另行发布。通过 Git 命令上传会自动遵守 .gitignore；网页拖拽上传时请只上传本发布包中的内容。

## Reproducibility / 复现与测试

```bash
python -m unittest discover -s tests -v
python bootstrap.py
python generate_all.py
python model/model.py
```

测试以离线模拟为主，覆盖来源规范化、重复检测、非法字段、POC与量产区分、两个模型的模拟请求与密钥保护、用户授权、流水线和审核。实际模型服务、官网页面、网络条件与企业真实试点效果不在离线测试的保证范围内。

## Limitations / 真实业务落地边界

- 固定监测入口并非全网覆盖；遵守 robots.txt，网页结构变化、访问失败或日期不明时留待人工核查。
- 简单证据子串匹配不能理解全部语义；跨来源同一项目的语义去重仍需人工。
- 定时任务需要本地进程持续运行，付费调用必须事先授权。不存在全天候云端服务。
- 本地单用户原型，不具备公司内网审批、多人权限、企业审计及生产级质量保证；不建议公开部署动态后端。
- 财务模型是简化现金代理，未纳入完整税费、营运资本、资本支出或残值。假设一定要经销售、财务、工程验证。
- 个人研究，使用 AI 辅助开发；非联合电子或任何其他公司官方系统，未声称上线、真实提效或企业收益。
- 第三方新闻、品牌与资料的权利归其所有；源链接与简短证据用于学习研究。公开样本并不授权转载完整网页正文。
