<p align="center">
  <img src="docs/assets/readme/banner.svg" alt="PaperPilot · 围绕你的课题，发现论文、读懂方法、连接想法" width="100%">
</p>

<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a>　|　<a href="#quick-start">开始使用</a> · <a href="docs/GETTING_STARTED.md">安装指南</a> · <a href="#contributing">参与共建</a></p>

**PaperPilot 是面向中文研究者的本地个人科研工作台。** 从一个还说不清楚的课题开始，你可以和助手一起找论文，挑出值得精读的几篇，边看原图边问方法，最后把自己的判断和论文之间的联系留在知识图谱里。检索、阅读和图谱适用于不同研究方向；具身智能研究者还可以直接看每日论文讲解 PPT、追踪相关会议的投稿截止。

<a id="highlights"></a>
## 从你手头的问题开始

| 你现在想做什么 | 从这里进入 |
| --- | --- |
| 只有研究问题，想知道先读哪几篇 | [论文检索与 AI 推荐](#search) · 按标题找、按条件筛、多轮讨论候选、生成学习路线 |
| 快速了解具身智能最近有哪些工作 | [热点发现](#daily-slides) · 每日精选、讲解 PPT、热门榜、HF 全量列表 |
| 用中文读懂一篇论文，弄清公式或实验 | [全文翻译与阅读报告](#reader) · [与助手聊论文](#chat) · 原图核对、五类标注、PDF 导出 |
| 找回读过的工作，弄清它与当前课题有什么关系 | [个人知识图谱](#graph) · 长期领域骨架、独立主线、逐条查看联系依据 |
| 管理待读、研究重点和多年积累的 PDF | [论文库与研究档案](#workspace) · 阅读进度、个人笔记、主线规划、本地存储 |
| 判断一场会议是否还来得及投稿 | [会议日程](#calendar) · 首次投稿截止、近五届录用率、系列关注与官方来源 |

<a id="preview"></a>
<a id="graph"></a>
## 个人知识图谱 · 读完之后，还能找回为什么值得读

两篇论文都提到「反馈」，可能一篇用视觉判断目标是否移动，另一篇用触觉判断抓取是否失败。图谱里最值得点开的地方是**两篇论文之间的连线**：它们具体共享什么机制，实验条件有何差异，哪一部分值得借到你的课题里？展开「查看依据」，可以对照双方材料，区分原文事实、类比与待验证的想法。

[![聚焦动作复用，左侧展开相关论文，右侧展示联系、研究用途和双方依据。](docs/assets/readme/knowledge.png)](docs/assets/readme/knowledge.png)

**领域图谱**围绕长期研究方向组织喜欢与收藏，优先展示核心参考和主要联系。**主线图谱**沿用这份骨架，再接入与具体课题相关的已读论文。浏览日报或加入待读清单的工作留在候选阶段。你可以广泛浏览，仍然保有一张围绕自身研究的图。

支持二维、三维、搜索与单篇聚焦。新增论文或补写思考后可增量更新，也可开启每周自动更新。

<a id="search"></a>
## 论文检索 · 知道篇名能搜，只有一个问题也能找

- **按论文名搜索。** 输入完整标题、简称或记得的几个词，查看候选，必要时转到 Google Scholar 核对。
- **按需筛选。** 从 arXiv、Hugging Face、papers.cool 中选择来源，组合关键词和时间范围，查看推荐与来源状态。
- **和助手一起找。** 例如先问「抓取失败后，机器人如何恢复？」，再补充「只看用触觉反馈、评估过移动目标的工作」。可以连续讨论，最后把候选整理成推荐清单，查看哪些论文已核实。刚进入一个方向时，还可以按已有基础和学习目标生成并保存学习路线。

<details>
<summary><strong>查看多轮论文推荐示例</strong></summary>

[![在论文检索中，用户与助手通过多轮对话将范围缩小到触觉反馈和抓取恢复。](docs/assets/readme/search.png)](docs/assets/readme/search.png)

</details>

<a id="daily-slides"></a>
## 热点发现 · 用一份讲解 PPT 判断是否值得精读

打开具身日报，先展开一句话概括，再点论文标题看已制作好的讲解幻灯片（PDF 阅读版）。浏览讲解无需下载原始论文或调用自己的模型。把想继续读的放进待读清单，已经看过的可以暂时略过，也可以找回来。

[![具身日报的每日论文、热门论文、一句话概括与待读入口。](docs/assets/readme/discovery.png)](docs/assets/readme/discovery.png)

错过几天，可以查近 7 天或 30 天的热门榜，按 HF 累计点赞查看当期入选论文的前 12 名。想看其他方向，切换到 HF 全量列表，可按自己的研究方向和主线做 AI 筛选。日报和讲解由独立维护的具身日报项目提供。[浏览具身日报](https://ipplab.github.io/embodied-ai-daily-papers/) · [项目源码](https://github.com/iPPLab/embodied-ai-daily-papers) · [小红书图文介绍](https://www.xiaohongshu.com/explore/6b002674000000002b01b47a)

<a id="reader"></a>
## 中文阅读 · 保留原图和公式，自己决定读多深

**全文翻译**按原文顺序连贯阅读，原图与表格保留，图注、表注译成中文。**阅读报告**支持速览、中文精读和数学精读，研究论文与综述各有讲解结构。你可以调整叙述顺序，也可以为数学精读提供自己的参考例文。两种成果分别保存，切换页签就能对照。

[![中文译文中的五色标注，从研究动机到实验边界，每种颜色都有文字标签。](docs/assets/readme/annotations.png)](docs/assets/readme/annotations.png)

**动机**（黄）指出为什么值得研究；**主张**（紫）、**方法**（蓝）、**证据**（绿）和**边界**（珊瑚色）分别指出作者提出什么、如何实现、实验支持什么，以及结论在什么条件下成立。★ 标出与你的研究主线或本篇关注点相关的原句。报告始终展示标注，译文可随时切换。旧报告和旧译文可点「补全 AI 标注」，直接在已保存的正文上补标。

<a id="chat"></a>
### 与助手聊论文 · 把问题问到实验细节

以 [π₀.₅](https://arxiv.org/abs/2504.16054) 为例：读到高层子任务与低层动作的分解时，可以追问「为什么不直接从总指令生成关节动作？」。左侧保留阅读报告，右侧展开解释；对话支持表格与 LaTeX，分栏宽度可调，发错的问题可以停止并编辑。

[![π₀.₅ 阅读报告与交流侧栏并排，展示方法讲解、公式和高低层推理的追问。](docs/assets/readme/reading.png)](docs/assets/readme/reading.png)

切换到「思考」，可以边读边记自己的判断、疑问和复现计划。笔记支持 Markdown、表格、LaTeX 和论文图表引用，可先预览再保存；点击公式可复制 LaTeX。

<details>
<summary><strong>查看 π₀.₅ 的中文翻译与思考笔记示例</strong></summary>

[![π₀.₅ 中文翻译旁的思考预览，包含阅读判断、待核对问题和公式。](docs/assets/readme/notes.png)](docs/assets/readme/notes.png)

</details>

双击图表可放大查看，就地调整裁剪、补图或修正中文图注。报告可连同公式、图表和标注导出 PDF。多篇论文可在不同标签页阅读，最多三个生成任务并行，其余排队，生成中也可停止。

<a id="workspace"></a>
## 论文库与研究档案 · 把阅读记录留给下一次研究

| 工作区 | 能留下什么 |
| --- | --- |
| **论文库** | 从 PDF、arXiv 链接或待读清单导入，单篇 PDF 支持 100 MB、最多 250 页，也可补录曾读论文。在读、已读记录进度，喜欢、收藏表达偏好；每篇可以单独保存自己的思考。 |
| **研究档案** | 填写方向、课题和最多三条研究主线，可为主线设置起止月份。推荐与解读会参考这些背景。AI 推荐的论文可标为「必读」或「扩展」，把关注问题逐项勾选。 |
| **空间管理** | 单篇或批量释放 PDF，保留报告和所需图片；也可单独删除报告。日后能从可用来源重新下载 PDF，或优先使用手动上传的版本。可再生高清图片按需加载，缓存上限为每账户 512 MiB。 |

论文、笔记、图谱与配置按本地用户分别保存；可选的持续记忆默认关闭。Codex 和 DeepSeek 使用同一套阅读与图谱规则，切换模型后仍可接着使用已有成果。


<a id="calendar"></a>
## 投稿前，先看还能首次投稿的会议

会议日程优先展示仍接受首次投稿、截止最近的会议。摘要注册已经结束时，即使全文还能上传，也能看出这一届是否还来得及。可以关注一个会议系列，按自己的时区查看截止时间，再去官方来源核对。CCF 与 TH-CPL 分类并列展示。点击会议名称可查看近五届主会录用率，点选年份核查单届，或用「更新近五届」逐届核查官方资料。投稿数与录用数齐全时按篇数计算；访问失败、证据不足或数据冲突会保留已有统计，并显示逐届结果。

[![会议日程历史演示。重点会议列出摘要和全文两个截止时间，下方卡片可以按方向和时区筛选。](docs/assets/readme/conferences.png)](docs/assets/readme/conferences.png)

<sub>以上为真实界面截图。π₀.₅ 展示已生成报告与译文的公开方法节选，交流和思考使用演示内容；其余示例使用演示数据。未包含个人研究档案。点击截图可查看原图，会议日期为历史快照。</sub>

<a id="quick-start"></a>
## 开始使用

准备 **Python 3.12、Node.js 22 和 Git**。下载项目，然后展开对应系统的安装命令。

```sh
git clone https://github.com/guoyuanhao-git/PaperPilot.git
cd PaperPilot
```

<details>
<summary><strong>macOS</strong></summary>

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci
npx playwright install chromium
./run.sh
```

之后也可以双击项目里的 `PaperPilot.app`。

</details>

<details>
<summary><strong>Windows · PowerShell</strong></summary>

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
npx.cmd playwright install chromium
.\run.cmd
```

之后也可以双击项目里的 `启动 PaperPilot.cmd`。

</details>

打开 [本机工作台](http://127.0.0.1:8765/)，创建本地用户。在「模型设置」中为当前用户完成 Codex 官方登录授权，或配置自己的 DeepSeek API Key，然后上传一份可选中文字的论文 PDF，或粘贴 arXiv 链接，试读第一篇。[安装与排错](docs/GETTING_STARTED.md) · [Windows 验证记录](docs/WINDOWS_VALIDATION.md)

PDF 的 100 MB 上限是所有账户共用的仓库默认值（100 × 1024² 字节），上传、链接下载和原文恢复保持一致。

界面以中文提供，论文库保存在本机。生成与问答会将本次所需材料发送给你选择的模型服务。

<a id="contributing"></a>
## 改成自己的科研工具

你可以从一个具体需求开始，比如接入实验室的论文来源、为综述设计自己的讲解顺序，或做一套更适合自己的阅读界面。前端在 `web/`，阅读和图谱逻辑在 `paperpilot/`，验证用例在 `tests/`。欢迎用脱敏示例反馈问题，或通过 PR 分享改进。[协作说明](docs/COLLABORATION.md) · [开发约定](AGENTS.md) · [Windows 交接](docs/WINDOWS_HANDOFF.md) · [语言适配](docs/LOCALIZATION.md)

感谢 [Hugging Face Daily Papers](https://huggingface.co/papers) 和[具身日报](https://ipplab.github.io/embodied-ai-daily-papers/)提供论文发现与讲解，也感谢 KaTeX、Playwright 和 3d-force-graph 等项目。[演示素材说明](docs/assets/readme/README.md)
