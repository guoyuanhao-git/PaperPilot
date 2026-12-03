<p align="center">
  <img src="docs/assets/readme/banner.svg" alt="PaperPilot · 面向中文读者的个人论文工作台" width="100%">
</p>

<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a></p>

<p align="center"><a href="#quick-start"><strong>开始使用</strong></a>　·　<a href="#reader">中文阅读</a>　·　<a href="#daily-slides">具身日报与 PPT</a>　·　<a href="#graph">个人知识图谱</a>　·　<a href="#calendar">会议日程</a></p>

PaperPilot 是为中文读者设计的本地论文工作台。导入一篇英文 PDF，就能按原文顺序读中文、对着图表追问实验细节。读完留下的问题和判断，还能用来发现它与你以前读过的工作有什么联系。

<a id="highlights"></a>
<a id="preview"></a>
<a id="reader"></a>
## 用中文读原文，把结论放回实验里看

有时你只想安静地读一篇中文版论文，有时你想问「这组实验真的支持作者的结论吗？」。同一篇论文可以同时保留**全文翻译**和**阅读报告**，在页签间切换。译文保留原图、表格和公式，图注译成中文。报告可以选速览、中文精读或数学精读，也可以按你关心的问题调整讲解顺序。

[![中文译文实景。控制器何时复用动作是方法，静态场景的对照结果是证据，目标突然移动则是方法的边界。](docs/assets/readme/annotations.png)](docs/assets/readme/annotations.png)

**标注随内容一起生成。** 阅读报告始终显示 AI 标出的主张、方法、证据和边界，★ 提醒你哪些句子与你的研究主线或本篇关注点有关。全文翻译里可以随时隐藏或显示标注，在同一句话上对照自己的判断。

<details>
<summary><strong>看一次边读边问：节省了计算，能说明机器人更可靠吗？</strong></summary>

[![左侧读报告中的方法与实验，右侧追问静态目标实验能否说明机器人在目标移动后也能完成抓取。](docs/assets/readme/reading.png)](docs/assets/readme/reading.png)

拖动分栏调整阅读和交流的宽度。双击图表可以放大核对，裁剪或图注有误也能就地修正。阅读报告可连同公式、图表和标注导出为 PDF。

</details>

<a id="daily-slides"></a>
## 先看一份讲解 PPT，再决定今天读哪篇

关注具身智能时，从 Hugging Face 每日论文里挑出一篇值得精读的工作，本身就要花时间。打开「热点发现」里的**具身日报**，先展开一句话概括，再点标题看已有的讲解幻灯片（PDF 阅读版）。看到值得追的工作，点「加入待读清单」即可，全程无需先下载论文或调用自己的模型生成 PPT。

[![具身日报里展开一篇论文的一句话概括，旁边可以切到热门论文，或将当前工作加入待读清单。](docs/assets/readme/discovery.png)](docs/assets/readme/discovery.png)

错过几天，可以查近 7 天或 30 天的热门榜，按 HF 累计点赞查看当期入选论文的前 12 名。关心其他方向，可以切到 HF 全量列表，按自己的研究方向和主线做 AI 筛选。日报与讲解由独立维护的具身日报项目提供。[浏览具身日报](https://ipplab.github.io/embodied-ai-daily-papers/) · [项目源码](https://github.com/iPPLab/embodied-ai-daily-papers) · [小红书图文介绍](https://www.xiaohongshu.com/explore/6b002674000000002b01b47a)

<a id="graph"></a>
## 读过几十篇之后，还能找回当初为什么把两篇放在一起

比如两篇机器人论文都讨论「反馈」。你可能想知道，它们是否用同一种信号纠正动作，以及其中一个方法能否用于自己的实验。点开图谱中的联系，可以查看具体机制、两边的材料依据和可能的用途，并回到论文核对。

[![选中「动作复用」后，图谱展开邻居，右侧呈现它与视觉反馈的具体联系、研究用途及依据入口。](docs/assets/readme/knowledge.png)](docs/assets/readme/knowledge.png)

| 你怎样对待一篇论文 | 它怎样进入图谱 |
| --- | --- |
| 看日报、看 PPT、放进待读 | 留作候选，图谱里不会多出一个节点。 |
| 标为已读 | 与某条研究主线相关时，可进入那条主线的图谱。 |
| ♥ 喜欢一个方法，或 ★ 收藏一篇核心参考 | 两者都进入长期领域图谱。总览优先展示收藏和主要联系，展开后也能看到喜欢的工作。 |

喜欢与收藏可在阅读过程中二选一。每条主线沿用长期领域图谱里的联系，再接入与课题有关的已读论文。换一个课题，积累下来的领域关系仍然可用。

<a id="calendar"></a>
## 投稿前，先看还能首次投稿的会议

会议日程优先展示仍接受首次投稿、截止最近的会议。摘要注册已经结束时，即使全文还能上传，也能看出这一届是否还来得及。可以关注一个会议系列，按自己的时区查看截止时间，再去官方来源核对。CCF 与 TH-CPL 分类并列展示。

[![会议日程历史演示。重点会议列出摘要和全文两个截止时间，下方卡片可以按方向和时区筛选。](docs/assets/readme/conferences.png)](docs/assets/readme/conferences.png)

<sub>以上为真实界面与演示数据。点击截图可查看原图。会议日期为历史快照。</sub>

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

打开 [本机工作台](http://127.0.0.1:8765/)，创建本地用户。在「模型设置」中接入本机已登录的 Codex CLI 或自己的 DeepSeek API Key，然后上传一份可选中文字的论文 PDF，或粘贴 arXiv 链接，试读第一篇。[安装与排错](docs/GETTING_STARTED.md) · [Windows 验证记录](docs/WINDOWS_VALIDATION.md)

**资料与空间。** 论文、报告、思考和图谱按用户保存在本机。生成和问答会将所需材料发送给选定的模型服务。读完可以释放原始 PDF，保留报告及其图片，日后再上传原文或从可用来源恢复。

<a id="contributing"></a>
## 改成自己的科研工具

你可以从一个具体需求开始，比如接入实验室的论文来源、为综述设计自己的讲解顺序，或做一套更适合自己的阅读界面。前端在 `web/`，阅读和图谱逻辑在 `paperpilot/`，验证用例在 `tests/`。欢迎用脱敏示例反馈问题，或通过 PR 分享改进。[协作说明](docs/COLLABORATION.md) · [开发约定](AGENTS.md) · [Windows 交接](docs/WINDOWS_HANDOFF.md) · [语言适配](docs/LOCALIZATION.md)

感谢 [Hugging Face Daily Papers](https://huggingface.co/papers) 和[具身日报](https://ipplab.github.io/embodied-ai-daily-papers/)提供论文发现与讲解，也感谢 KaTeX、Playwright 和 3d-force-graph 等项目。[演示素材说明](docs/assets/readme/README.md)
