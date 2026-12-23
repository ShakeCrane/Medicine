# AGENTS.md — Medicine 仓库治理规范

**适用范围：** 本文件适用于 `ShakeCrane/Medicine` 仓库的所有 Agent、协作者和自动化流程。
**生效日期：** 2026-12-23
**规范目标：** 建设可审计、可复现、合规且可直接用于 arXiv 提交的医学/生物医学文献与数据分析研究成果库。

---

## 0. 总原则与指令优先级

1. **科学真实性、隐私合规与非临床免责声明高于交付速度与篇数。** 不得为赶投稿或凑论文而夸大证据强度。
2. **最新明确的用户决定优先。** 发生冲突时依次遵循：用户最新明确指令 → 本文件 → `README.md`、`docs/` 与对应论文目录中的说明。
3. **不得假定自己是唯一工作的 Agent。** 开工前必须检查 Git 分支、工作区、worktree 与未提交改动，不得覆盖他人工作。
4. **与 `Mathematics` 共享同一套仓库结构、署名、排版与 arXiv 打包规范**（见第 3、7、9 节），但医学/生物医学论文**不要求** Lean 4 形式化；取而代之的是匿名化数据、零密钥复现脚本、真实日志与强制非临床免责声明。

## 1. 仓库身份、位置与边界

- 规范仓库：`https://github.com/ShakeCrane/Medicine`
- 服务器统一工作目录：`/mnt/data1t/Research/Docs/Medicine`
- 远端名称：`origin`，默认发布分支：`main`
- PDF 编译工具：`/home/shakecrane/.local/bin/tectonic`
- **禁止混用**：不得把本仓库与 `/mnt/data1t/Research/Runs/OpenGoat-Rare-Diseases/` 或其他运行目录混放；上游实验数据须经**脱敏、匿名化、去版权全文**后才能按 `support/` 结构归档。

## 2. 仓库结构与文件夹权限（可写 / 禁写）

### 2.1 必须保持的顶层结构

| 路径 | 职责 | Agent 是否可写 |
| :--- | :--- | :--- |
| `AGENTS.md` | 本治理规范 | 仅用户要求修订治理规则时可改 |
| `README.md` | 仓库简介与入口索引 | 新增/更名论文时同步更新 |
| `CITATION.cff` | 仓库引用元数据 | 新增/发版论文时同步更新 |
| `LICENSE` / `LICENSE-APACHE` / `LICENSE-CC-BY-4.0` | 仓库双许可文件 | 禁改（除非用户明确授权） |
| `docs/` | `MANUSCRIPTS.md`（目录总表）、`REPRODUCIBILITY.md`（复现规范） | 新增/更新论文时同步维护 |
| `preprints/<Title-Month-DD-YYYY>/` | 权威论文源码、PDF、引用与复现支持材料 | **可写**（按 2.2 严格结构） |
| `submission/<Title>/` | 无日期后缀的 arXiv 投稿包 | **可写**（按 2.3 严格结构） |

不得擅自重排或迁移既有顶层目录，也不得在根目录散落临时文件、脚本或 PDF。

### 2.2 单篇论文目录规范（`preprints/<Title-Month-DD-YYYY>/`）

命名格式：`Title-Case-With-Hyphens-Month-DD-YYYY`（例：`Task-Selection-and-Agreement-in-Multi-Agent-Biomedical-Literature-Reading-December-21-2026`）。内部固定包含：

- `README.md`：标题、作者、版本、研究状态、主结论、文件索引、复现命令与医学/证据边界说明；
- `build/source/main.tex`：**唯一权威 LaTeX 源码**；
- `article.pdf`：由当前 `main.tex` 通过 `tectonic` 重新编译并完成页面检查的 PDF；
- `citation.bib`：该论文对应版本的 BibTeX 条目；
- `support/`：
  - `experiment.py`（零密钥、可直接运行的复现脚本）；
  - `experiment.log`（由 `experiment.py` 实际运行生成的真实日志，严禁手写或篡改）；
  - `verification.md`（核验步骤、数值核对清单与限制说明）；
  - 匿名化聚合数据与摘要文件（如 `dataset_tasks_anonymized.csv`、`audit_summary.json`）。

### 2.3 投稿包目录规范（`submission/<Title>/`）

命名格式：与论文标题一致，**不带日期后缀**（例：`submission/Task-Selection-and-Agreement-in-Multi-Agent-Biomedical-Literature-Reading/`）。固定包含 4 个文件：

- `article.pdf`（与 `preprints/<...>/article.pdf` 字节一致）；
- `source.tar.gz`（可直接提交 arXiv 的干净 LaTeX 源码包，不含临时缓存与系统路径）；
- `submission-guide.md`（分类建议、摘要、AI 贡献披露、许可说明与上传检查项）；
- `SHA256SUMS`（对本投稿包内文件的 SHA-256 校验清单）。

### 2.4 严禁提交的内容（公开卫生红线）

- API 密钥、访问令牌、账号凭据、个人机器路径；
- 患者个人可识别信息（PII）或未脱敏临床记录；
- 受版权保护的出版商论文全文；
- 给 AI Agent 的提示词（`prompt.md` 等）、聊天记录、内部催办计划、一次性调试输出或构建缓存。

## 3. 论文格式、作者署名与排版规范（硬性锁定）

所有新论文必须严格沿用与 `Mathematics`（Family 006）及 `Medicine`（Family 001）完全一致的 `amsart` 版式与署名块：

```latex
\documentclass[11pt,a4paper]{amsart}
\usepackage[margin=28mm,footskip=14mm]{geometry}
\usepackage{amsmath,amssymb,amsthm,mathtools,booktabs}
\usepackage{xcolor,tikz}
\definecolor{ink}{HTML}{184866}
\definecolor{ochre}{HTML}{A54A20}
\usepackage[colorlinks=true,linkcolor=ink,citecolor=ink,urlcolor=ink]{hyperref}
\hypersetup{pdftitle={<Paper Title>},pdfauthor={Shaoxun Fang and AI Assistant}}
\pagestyle{plain}
\raggedbottom
\setlength{\emergencystretch}{1.5em}
\begin{document}
\begin{center}
{\fontsize{20}{24}\selectfont <Paper Title>\par}
\vspace{12pt}
{\fontsize{15}{18}\selectfont Shaoxun Fang and AI Assistant\par}
\vspace{3pt}
{\fontsize{13}{16}\selectfont Westlake University\par}
\vspace{2pt}
{\fontsize{11}{14}\selectfont \href{mailto:fangshaoxun@westlake.edu.cn}{\color{black}fangshaoxun@westlake.edu.cn}\par}
\vspace{9pt}
{\small <DD Month YYYY>\par}
\end{center}
```

硬性规则：

1. **作者行固定为**：`Shaoxun Fang and AI Assistant`（注意大小写为小写 `and`），第二行 `Westlake University`，第三行 `fangshaoxun@westlake.edu.cn`。未经用户明确指示，**不得擅自更改、增删或重排作者、单位或邮箱**。
2. `hypersetup` 中的 `pdfauthor` 必须与正文作者行完全一致；`pdftitle` 与正文标题一致。
3. 编译工具统一使用 `/home/shakecrane/.local/bin/tectonic`；编译后必须确认页数、交叉引用、图表编号、无溢出及视觉效果正常。
4. 若某目标投稿平台（如 arXiv 或期刊）对 AI 署名另有要求，先向用户说明并按确认结果制作 venue-specific 副本，不擅自修改仓库主稿署名。

## 4. 医学真实性与复现要求

1. **严格可复现**：`preprints/*/` 中每一个定量数字、比例、p 值、置信区间与表格单元格，都必须由 `support/` 中已提交的匿名化数据通过零密钥 `support/experiment.py` 复现，并写入 `support/experiment.log`。
2. **医学诚实边界（强制非临床免责声明）**：不得将文献共现、知识图谱推断或多 Agent 文本阅读一致性表述为药物安全性或临床疗效的证明。每篇论文必须在摘要或结论附近保留明确的非临床研究免责声明（Non-clinical disclaimer）。
3. **文献核实**：每条引用均须核实作者、标题、年份、期刊/预印本编号及 DOI/URL；严禁虚构参考文献或把二手转述当原文。
4. **AI 贡献披露**：必须在 `submission-guide.md` 与论文相应说明中如实披露 AI 参与范围，不得虚构人类临床审稿或作者同意。

## 5. 多 Agent 协作与 Git 安全

1. 开工前必查：`git status --short --branch`、`git worktree list`、最近提交；发现其他 Agent 未提交改动时保留原状，不得使用 `git stash`、`git clean`、`git reset --hard`。
2. 仅暂存本任务明确修改的文件；禁止盲目 `git add -A`；提交前检查 `git diff --cached` 与 `git diff --check`。
3. 使用 **Conventional Commits**（如 `feat(medicine): ...`、`fix(medicine): ...`、`chore(medicine): ...`、`docs(governance): ...`）。
4. 禁止 `force push` 或重写共享历史；推送前确认远端 `origin/main` 可 fast-forward，推送后核对远端 commit SHA 与本地一致。

## 6. 端到端自动化出稿流水线

当用户要求“根据某批进展写论文并推送”时，写论文 Agent 必须按以下闭环执行，让用户只需到远端下载 PDF 上传 arXiv：

1. **检查与定位**：读取本文件、`README.md`、`docs/MANUSCRIPTS.md`、`docs/REPRODUCIBILITY.md` 及源研究数据；检查 `git status`。
2. **脱敏与复现**：将必要数据脱敏写入 `preprints/<Title-Month-DD-YYYY>/support/`，编写并运行零密钥 `support/experiment.py`，生成真实 `support/experiment.log` 与 `support/verification.md`。
3. **撰稿与排版**：按第 3 节锁定模板撰写 `build/source/main.tex`（含强制非临床免责声明、完整引用核实），同步编写 `citation.bib` 与 `README.md`。
4. **编译与质检**：用 `/home/shakecrane/.local/bin/tectonic` 编译生成 `article.pdf`，确认零致命错误、引用无 `??`、表格无越界、所有数字与 `experiment.log` 严格一致。
5. **打包投稿件**：创建/更新 `submission/<Title>/`，放入一致的 `article.pdf`、`source.tar.gz`、`submission-guide.md` 与 `SHA256SUMS`。
6. **同步索引**：更新 `docs/MANUSCRIPTS.md`、`README.md`、`CITATION.cff`；重命名标题时必须同步更新全部引用、目录与校验和。
7. **提交与推送**：执行 `git diff --check`、精确暂存、Conventional Commit 提交并 fast-forward 推送至 `origin/main`；向用户汇报远端 commit SHA、`article.pdf` 路径与已知限制。
8. **外部投稿边界**：Agent **不得**擅自代表用户在 arXiv 或其他外部平台点击最终提交、确认版权/许可或公开撤换版本；由用户自行下载 PDF 与源码包提交。
