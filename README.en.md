<p align="center">
  <img src="docs/assets/readme/banner.en.svg" alt="PaperPilot · A personal workspace for reading papers in Chinese" width="100%">
</p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<p align="center"><a href="#quick-start"><strong>Get started</strong></a> · <a href="#reader">Reader</a> · <a href="#daily-slides">Daily papers &amp; slides</a> · <a href="#graph">Research graph</a> · <a href="#calendar">Conference deadlines</a></p>

PaperPilot is a local research workspace built for Chinese readers. Import an English paper, read it in Chinese with the original figures, and ask questions alongside the text. When you revisit a topic months later, your notes and reading history help you trace connections between papers.

<a id="highlights"></a>
<a id="preview"></a>
<a id="reader"></a>
## Read the paper in Chinese and check what the experiments support

Open the **translation** to follow the authors’ argument in order, with equations, original figures and tables, and Chinese captions. Switch to the **reading report** for a quick overview, a close reading, or a mathematical walkthrough. You can also change the order of the explanation to match the question that brought you to the paper.

[![The Chinese translation distinguishes a controller’s method, evidence from static scenes, and its limitation when the target moves.](docs/assets/readme/annotations.png)](docs/assets/readme/annotations.png)

Both views come with annotations generated alongside the text. Reports always show the passages the AI marks as **claims, methods, evidence, and limitations**. A ★ singles out passages relevant to your research thread or a question you saved for this paper. In the translation, switch the marks off to form your own judgment, then back on to compare.

<details>
<summary><strong>See a reading session: does saving computation make the robot more reliable?</strong></summary>

[![A reading report and a follow-up conversation about what a static-target experiment can establish.](docs/assets/readme/reading.png)](docs/assets/readme/reading.png)

Drag the divider to make room for either the report or the conversation. Double-click a figure for a closer look, or correct a crop or caption where you spotted the problem. Export the report as a PDF with its equations, figures, and annotations.

</details>

<a id="daily-slides"></a>
## Preview the slide deck before committing to a paper

If you follow embodied AI, the daily Hugging Face list can take a while to sift through. In **Embodied AI Daily Papers**, expand a one-sentence summary and click the title to open the prepared slide deck as a PDF. Add promising work to your reading queue. Previewing the slides requires neither the original paper PDF nor a call to your own model.

[![The daily feed shows a one-sentence summary, a reading-queue action, and a tab for popular papers.](docs/assets/readme/discovery.png)](docs/assets/readme/discovery.png)

Catching up after a week away? The 7- and 30-day charts show up to 12 eligible papers, ranked by cumulative Hugging Face likes. For other research areas, open the full HF list and filter it with your research interests and threads. The feed and slides come from the independently maintained Embodied AI Daily Papers project. [Browse the daily papers](https://ipplab.github.io/embodied-ai-daily-papers/) · [Source repository](https://github.com/iPPLab/embodied-ai-daily-papers)

<a id="graph"></a>
## Remember why two papers belonged together

Two robotics papers may both mention *feedback*. Do they use the same signal to correct an action? Could either approach work in your experiment? Select a connection to inspect the mechanism, the evidence on each side, and a possible research use. Open either paper to check the interpretation.

[![A focused graph of action reuse, with related papers on the left and the basis for a connection on the right.](docs/assets/readme/knowledge.png)](docs/assets/readme/knowledge.png)

| What you do with a paper | Where it belongs |
| --- | --- |
| Browse the slides or save it for later | It stays outside the graph. |
| Mark it as read | It can enter the graph for a research thread it bears on. |
| ♥ Like a useful method or ★ favorite a lasting reference | Both enter your long-term field graph. The overview prioritizes favorites and key connections. Expand it to see liked work too. |

You can choose either preference while reading. Each research thread inherits connections from the field graph and adds relevant papers you have read. Changing projects preserves the relationships you have already built.

<a id="calendar"></a>
## Find the next conference you can still submit to

The conference board brings the nearest open **first-submission deadline** to the top. Separate abstract and full-paper dates let you see when missing registration rules out a new submission. Follow a conference series across editions, view deadlines in your time zone, and check the official source. CCF and TH-CPL ratings are shown side by side.

[![A historical conference board with abstract and full-paper deadlines, parallel ratings, and a time-zone selector.](docs/assets/readme/conferences.png)](docs/assets/readme/conferences.png)

<sub>Screenshots show the actual Chinese interface with demo data. Click any image for the full resolution. Conference dates are a historical snapshot.</sub>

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

Open the [local workspace](http://127.0.0.1:8765/) and create a local user. In **模型设置** (model settings), connect your signed-in Codex CLI or your own DeepSeek API key. Upload a paper with selectable text, or paste an arXiv link to start reading. [Setup and troubleshooting (Chinese)](docs/GETTING_STARTED.md) · [Windows verification](docs/WINDOWS_VALIDATION.md)

**Storage and privacy.** Your papers, reports, notes, and graphs are saved per user on your computer. Generation and chat send the material needed for the task to your chosen model service. Reclaim disk space by releasing the original PDF while retaining the report and its figures. You can later upload the PDF again or restore it from an available source.

<a id="contributing"></a>
## Make it your own

Bring in your lab’s paper feed, design a reading sequence for surveys, or adapt the interface to the way you take notes. The frontend lives in `web/`, the reading and graph logic in `paperpilot/`, and tests in `tests/`. Bug reports with anonymized examples and pull requests are welcome. [Contributing](docs/COLLABORATION.md) · [Development guidelines](AGENTS.md) · [Windows handoff](docs/WINDOWS_HANDOFF.md) · [Localization](docs/LOCALIZATION.md)

Thanks to [Hugging Face Daily Papers](https://huggingface.co/papers) and [Embodied AI Daily Papers](https://ipplab.github.io/embodied-ai-daily-papers/) for discovery and slide decks, and to KaTeX, Playwright, and 3d-force-graph. [About the demo assets](docs/assets/readme/README.md)
