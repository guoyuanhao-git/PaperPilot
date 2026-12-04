<p align="center">
  <img src="docs/assets/readme/banner.en.svg" alt="PaperPilot · A local research workspace for finding, reading, and connecting papers" width="100%">
</p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong>　|　<a href="#quick-start">Get started</a> · <a href="docs/GETTING_STARTED.md">Setup guide (Chinese)</a> · <a href="#contributing">Contributing</a></p>

**PaperPilot is a local research workspace for Chinese readers.** Start with a question, discuss what to read, examine figures alongside the paper, and keep the connections you uncover in a personal knowledge graph. Search, reading, and graphs work across research fields. For embodied AI, PaperPilot also brings together daily paper briefings, ready-made slide decks, and conference deadlines.

<a id="highlights"></a>
## What are you working on?

| I want to… | Start here |
| --- | --- |
| Find papers on a question I can’t yet put into keywords | [Search and AI recommendations](#search) · Title lookup, source filters, multi-turn discovery, and learning paths |
| Catch up on embodied AI | [Daily papers](#daily-slides) · Curated picks, slide decks, popularity charts, and the full Hugging Face list |
| Understand a paper or question an experiment | [Chinese translation and reports](#reader) · [Chat alongside a paper](#chat) · Original figures, five annotation types, and PDF export |
| Recall how earlier work relates to my current project | [Personal knowledge graph](#graph) · A long-term field graph, separate research threads, and evidence for individual connections |
| Organize papers, questions, and PDFs over time | [Library and research profile](#workspace) · Reading progress, notes, project timelines, and storage management |
| Find out where I can still submit | [Conference deadlines](#calendar) · First-submission cutoffs, acceptance rates for five editions, followed series, and official sources |

<a id="preview"></a>
<a id="graph"></a>
## A knowledge graph that remembers why you connected two papers

Two papers may both discuss *feedback*. One might use vision to detect a moving target, while the other uses touch to detect a failed grasp. Select the connection to see the mechanism, the difference in experimental conditions, and how either approach might inform your project. Open the evidence to check what each paper supports and where the proposed connection is an analogy or a hypothesis.

[![A focused graph with related papers on the left and the reason, research use, and evidence for a connection on the right.](docs/assets/readme/knowledge.png)](docs/assets/readme/knowledge.png)

The **field graph** organizes liked and favorite papers around your long-term interests. Its overview prioritizes favorites and key connections. Each **research thread** reuses that structure and adds relevant papers you have marked as read. Browsing a slide deck or saving a paper for later leaves it in your queue. You can follow a broad field without crowding your graph.

Explore in 2D or 3D, search for a paper, or focus on its neighbors. Update incrementally after adding a paper or revising a note, or enable weekly updates.

<a id="search"></a>
## Search with a title, a set of filters, or an unfinished idea

- **Have a paper in mind?** Search by title, abbreviation, or a few words you remember. Inspect the matches or continue in Google Scholar.
- **Know the search criteria?** Select arXiv, Hugging Face, or papers.cool and combine keywords with a date range. Results include source status.
- **Still refining the question?** Start with “How do robots recover from failed grasps?” Then narrow the search to tactile feedback and experiments with moving targets. Discuss candidates over several turns, turn the shortlist into recommendations, and see which titles were verified. When starting a new topic, generate and save a learning path based on what you already know.

<details>
<summary><strong>See a multi-turn paper search</strong></summary>

[![A conversation narrows a paper search from grasp recovery to tactile feedback and moving targets.](docs/assets/readme/search.png)](docs/assets/readme/search.png)

</details>

<a id="daily-slides"></a>
## Preview a slide deck before committing to a paper

In Embodied AI Daily Papers, expand a one-sentence summary and click the title to open a prepared slide deck in PDF format. Previewing it requires neither the original paper PDF nor a call to your own model. Queue promising work, skip a paper for the day, or restore a skipped item.

[![The daily feed with a one-sentence summary, a reading-queue action, and a tab for popular papers.](docs/assets/readme/discovery.png)](docs/assets/readme/discovery.png)

The 7- and 30-day charts show up to 12 eligible papers ranked by cumulative Hugging Face likes. Open the full HF list to explore other fields and filter by your interests and research threads. The independent Embodied AI Daily Papers project provides the feed and slide decks. [Browse the daily papers](https://ipplab.github.io/embodied-ai-daily-papers/) · [Source repository](https://github.com/iPPLab/embodied-ai-daily-papers)

<a id="reader"></a>
## Read in Chinese with the original figures and equations

The **translation** follows the authors’ argument in order and retains figures and tables with Chinese captions. The **reading report** offers an overview, a close reading, or a mathematical walkthrough. Research papers and surveys have distinct structures. Adjust the narrative sequence or supply a style example for mathematical explanations. Both documents are saved independently and share the same reader.

[![Five labeled highlights in a Chinese translation, from the problem motivating action reuse to the conditions where it breaks down.](docs/assets/readme/annotations.png)](docs/assets/readme/annotations.png)

**Motivation** (yellow) identifies the problem that made the work worth doing. **Claim** (purple), **method** (blue), **evidence** (green), and **limitation** (coral) distinguish what the authors propose, how it works, what the experiments support, and where the result applies. A ★ flags relevance to your thread or saved question. Reports always show their annotations. Translations let you hide them. Select **补全 AI 标注** on an older report or translation to annotate the saved text.

<a id="chat"></a>
### Ask follow-up questions alongside the paper

Using [π₀.₅](https://arxiv.org/abs/2504.16054) as an example, read the decomposition into high-level subtasks and low-level actions, then ask: “Why not generate joint actions directly from the overall instruction?” Keep the report in view while discussing the method. The resizable chat pane supports tables and LaTeX. Stop a message sent too soon, edit it, and try again.

[![A π₀.₅ reading report alongside a discussion of high-level and low-level inference, with equations and a comparison table.](docs/assets/readme/reading.png)](docs/assets/readme/reading.png)

Switch to **思考** (notes) to record judgments, open questions, and reproduction plans alongside the report. Notes support Markdown, tables, LaTeX, and paper-figure references, with a preview before saving. Click an equation to copy its LaTeX.

<details>
<summary><strong>See the π₀.₅ translation alongside reading notes</strong></summary>

[![A π₀.₅ translation next to a notes preview with reading judgments, questions to check, and an equation.](docs/assets/readme/notes.png)](docs/assets/readme/notes.png)

</details>

Double-click a figure to inspect it, correct a crop or caption, or add a missing figure. Export the report with equations, figures, and annotations as a PDF. Open different papers in separate tabs while up to three generation jobs run concurrently. Further jobs queue, and a running generation can be stopped.

<a id="workspace"></a>
## A library and profile that carry over to the next project

| Workspace | What it keeps |
| --- | --- |
| **Paper library** | Import PDFs, arXiv links, queued papers, or work you read earlier. Each PDF can be up to 100 MB and 250 pages. Reading status tracks progress. Likes and favorites record preference. Each paper has space for your own notes. |
| **Research profile** | Record interests, projects, and up to three research threads with start and end months. Recommendations and reports use that context. For an AI-recommended paper, choose core or supplementary reading and check off questions as you resolve them. |
| **Storage** | Release PDFs individually or in batches while retaining reports and their images. Reports can be deleted separately. Restore a paper from an available source or supply your own PDF. Regenerable high-resolution images load on demand and share a 512 MiB cache per user. |

Papers, notes, graphs, and settings are stored separately for each local user. Optional persistent assistant memory starts off. Switching between Codex and DeepSeek preserves saved work and uses the same reading and graph rules.


<a id="calendar"></a>
## Find the next conference you can still submit to

The conference board brings the nearest open **first-submission deadline** to the top. Separate abstract and full-paper dates let you see when missing registration rules out a new submission. Follow a conference series across editions, view deadlines in your time zone, and check the official source. CCF and TH-CPL ratings are shown side by side. Click a conference name to inspect main-conference acceptance rates for its five most recent editions. Check one year or update all five against official sources. Rates use submitted and accepted counts when both are available. Failed source access, insufficient evidence, or conflicts preserve earlier statistics and appear in the per-edition results.

[![A historical conference board with abstract and full-paper deadlines, parallel ratings, and a time-zone selector.](docs/assets/readme/conferences.png)](docs/assets/readme/conferences.png)

<sub>Screenshots show the actual Chinese interface. The π₀.₅ examples use public-method excerpts from a generated report and translation, with staged discussion and notes; other examples use demo data. No personal research profile is shown. Click any image for the full resolution. Conference dates are a historical snapshot.</sub>

<a id="quick-start"></a>
## Get started

Install **Python 3.12, Node.js 22, and Git**. Clone the repository, then expand the instructions for your platform.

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

For subsequent launches, double-click `PaperPilot.app` in the project folder.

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

For subsequent launches, double-click `启动 PaperPilot.cmd` in the project folder.

</details>

Open the [local workspace](http://127.0.0.1:8765/) and create a local user. In **模型设置** (model settings), complete the official Codex sign-in for the current local user, or configure your own DeepSeek API key. Upload a paper with selectable text, or paste an arXiv link to start reading. [Setup and troubleshooting (Chinese)](docs/GETTING_STARTED.md) · [Windows verification](docs/WINDOWS_VALIDATION.md)

The 100 MB PDF limit (100 × 1024² bytes) is a repository default shared by all accounts, covering uploads, URL downloads, and PDF restoration.

The interface is in Chinese. PaperPilot stores your library locally. Generation and chat send task material to the model service you select.

<a id="contributing"></a>
## Make it your own

Bring in your lab’s paper feed, design a reading sequence for surveys, or adapt the interface to the way you take notes. The frontend lives in `web/`, the reading and graph logic in `paperpilot/`, and tests in `tests/`. Bug reports with anonymized examples and pull requests are welcome. [Contributing](docs/COLLABORATION.md) · [Development guidelines](AGENTS.md) · [Windows handoff](docs/WINDOWS_HANDOFF.md) · [Localization](docs/LOCALIZATION.md)

Thanks to [Hugging Face Daily Papers](https://huggingface.co/papers) and [Embodied AI Daily Papers](https://ipplab.github.io/embodied-ai-daily-papers/) for discovery and slide decks, and to KaTeX, Playwright, and 3d-force-graph. [About the demo assets](docs/assets/readme/README.md)
