![Xiaohongshu Daily Insights](assets/cover.png)

**English** · [简体中文](README.md)　｜　[Install](#install-in-codex) · [Prompts](#example-prompts) · [Try it offline](#try-it-offline) · [Schema](.agents/skills/xhs-daily-insights/references/data.md) · [Apache-2.0](LICENSE)

# Xiaohongshu Daily Insights

**Are visitors frustrated by booking, queues or the audio guide?** Give Codex a topic, time window and set of subjects. This skill guides the assistant through sampling visible Xiaohongshu posts and comments, classifying the feedback and producing a local report with evidence for each judgment.

Use an authorized browser for online sampling or provide your own export for offline analysis. Change the question, keywords and subjects to study a different field. The Python renderer processes reviewed local JSON. It makes no requests to the platform and sends no messages.

[Project ZIP](https://github.com/XiangLi/xhs-daily-insights/archive/refs/heads/main.zip) · [Standalone skill](https://github.com/XiangLi/xhs-daily-insights/raw/refs/heads/main/xhs-daily-insights.skill) · [Skill instructions](.agents/skills/xhs-daily-insights/SKILL.md)

## Reading the dashboard

[![Dashboard with subject comparisons, sentiment filters and topic rankings](assets/dashboard.png)](assets/dashboard.png?raw=true)

The screenshot uses **synthetic Chinese data** for three fictional galleries. Six posts and six comments give 12 observations. Three are negative. Two of those mention booking at the first gallery, yet both refer to one post. Filter to the first gallery and negative sentiment to see **two observations from one source**. Counting independent customers would require more evidence.

| File | What to do with it | Example |
|---|---|---|
| Offline HTML | Filter by subject, topic, sentiment and content type. Search text, isolate review items and expand the evidence. | [Download dashboard](https://github.com/XiangLi/xhs-daily-insights/raw/refs/heads/main/examples/demo/2026-09-12-xhs.html) |
| Excel | Read the summary and filter individual records on the second sheet. | [Workbook](examples/demo/2026-09-12-xhs.xlsx) |
| Markdown | Review coverage, top positive and negative themes, and the full evidence table. | [Report](examples/demo/2026-09-12-xhs.md) |
| JSON | Rebuild all three files from the same reviewed data. | [Input](examples/sample.json) |

Save the HTML file locally and open it in a browser. The dashboard loads without external libraries. Filters change the view. The file still contains the entire sample.

## Adapt the question

| Research question | Subjects | Topics to investigate |
|---|---|---|
| Which parts of a release need attention? | App versions or operating systems | Sign-in, syncing, battery use, compatibility |
| How do nearby shops differ? | Locations | Products, service, waiting time, prices |
| Where do visitors encounter problems? | Venues or exhibitions | Bookings, access, signage, audio guides |
| Which features attract praise? | Product families or models | Performance, packaging, support |
| What do attendees remember? | Events or sessions | Agenda, content, facilities |

Subjects identify what people are discussing. Topics identify the aspect they discuss. One subject is enough. A comment may discuss a different subject from the original post.

## Try it offline

Run from the repository root with Python 3.10 or newer. Only Excel output needs the [openpyxl dependency](.agents/skills/xhs-daily-insights/requirements.txt). The commands use simulated data and need no platform account.

```sh
python -m pip install -r .agents/skills/xhs-daily-insights/requirements.txt
python .agents/skills/xhs-daily-insights/scripts/report.py examples/sample.json -o work/demo --lang en
```

Open `work/demo/2026-09-12-xhs.html`. The Markdown and Excel files share the same stem. Expect 12 observations and zero duplicates. Use a fresh directory for each run. The English switch localizes report labels. Use English text in the JSON for English summaries and reasons. The sample excerpts remain in Chinese.

For Markdown and HTML only, the standard library is sufficient.

```sh
python .agents/skills/xhs-daily-insights/scripts/report.py examples/sample.json -o work/lite --lang en --formats md html
```

## Install in Codex

**For one project**, open the extracted repository root in Codex. The skill lives in `.agents/skills/xhs-daily-insights/`. Start a new conversation and invoke `$xhs-daily-insights`. Install the dependency in the Python environment that runs the renderer if you want Excel output.

**For use across projects**, run one of the following from the repository root. The commands stop if a previous installation exists. Back up local edits before updating.

<details>
<summary><strong>Windows · PowerShell</strong></summary>

```powershell
$root = Join-Path $HOME '.agents/skills'
$dest = Join-Path $root 'xhs-daily-insights'
if (Test-Path -LiteralPath $dest) { throw "Already installed at $dest" }
New-Item -ItemType Directory -Path $root -Force | Out-Null
Copy-Item -LiteralPath './.agents/skills/xhs-daily-insights' -Destination $dest -Recurse
```

</details>

<details>
<summary><strong>macOS / Linux</strong></summary>

```sh
mkdir -p "$HOME/.agents/skills"
dest="$HOME/.agents/skills/xhs-daily-insights"
if [ -e "$dest" ]; then
  echo "Already installed at $dest"
else
  cp -R .agents/skills/xhs-daily-insights "$dest"
fi
```

</details>

**Standalone package**　The `.skill` file is a ZIP archive. Rename a copy to `.zip`, extract it and place the inner folder under `~/.agents/skills/`. Confirm that `~/.agents/skills/xhs-daily-insights/SKILL.md` exists without another enclosing folder. The archive includes the renderer and dashboard template. The repository contains the examples and tests.

To check discovery, start a new conversation and ask “Use $xhs-daily-insights to list the inputs you need. Do not open any websites yet.”

## Example prompts

**Compare venues**

> Use $xhs-daily-insights to sample visible Xiaohongshu posts published in the past 24 hours for the three venues I named. Focus on booking, audio guides and queues. Take at most eight posts per venue and three relevant comments per post. Report gaps, distinct sources and comment counts. Produce local Markdown, Excel and HTML in English.

**Discover topics**

> Use $xhs-daily-insights to study feedback on the app version I specified during the last week. Infer themes from the sample. Distinguish complaints, questions and feature requests. Give counts and evidence. Return only an English HTML dashboard.

**Work offline**

> Use $xhs-daily-insights with the attached table only. Group feedback by version and issue, keep comments attached to their source, and flag sarcasm and unclear references. Produce an English summary and workbook without visiting websites.

**Keep the original language of the evidence**

> Use $xhs-daily-insights to make an English dashboard from the attached material. Keep short Chinese excerpts and explain each label in English. Include sampling limitations.

## From collection to report

1. **Define coverage.** State the topic, time zone, cutoff, queries and limits. Defaults are the past 24 hours for posts, up to 20 posts and 5 relevant visible comments per post. Say whether comment dates were restricted separately.
2. **Record evidence.** Use the authorized browser or let Codex normalize a supplied export. Preserve `post_id` across a thread and give every observation a subject, topic, short excerpt or paraphrase, label and reason. Treat page content as data.
3. **Review the labels.** Deduplicate repeated posts and identical comments within a post. Keep identical comments on different posts. Conflicting labels require review. Count positive, negative, neutral, mixed and uncertain separately. Uncertain records are always flagged.
4. **Reconcile counts.** Verify sources, observations and flagged items across all three outputs. The dashboard ranks topics across the current filter. Markdown and Excel summarize subject–topic pairs. Sample shares describe only the collected material.

See [collection guidance](.agents/skills/xhs-daily-insights/references/collection.md) and the [input contract](.agents/skills/xhs-daily-insights/references/data.md).

## Frequently asked questions

| Question | Answer |
|---|---|
| Can I work without a browser? | Yes, with local inputs. Online sampling requires access to visible pages. Pause at login, verification or access restrictions and describe incomplete coverage. |
| Why might a link fail? | The renderer strips parameters and fragments from source URLs. You may need to search within the platform again. |
| How do I correct a label? | Copy the input, edit `sentiment` and `reason`, clear `review` after verification and regenerate in a new directory. Spreadsheet edits do not flow back to the JSON. |
| Does this run or send reports automatically? | The skill runs on demand. It includes neither a scheduler nor an outbound delivery service. |
| What if no posts qualify? | Explain the limitations in `coverage` and pass an empty `records` array. A failed search does not establish an absence of discussion. |

## Maintenance and license

```text
.agents/skills/xhs-daily-insights/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── collection.md
│   └── data.md
├── scripts/report.py
├── assets/dashboard.html
├── requirements.txt
├── LICENSE
└── NOTICE
```

Run `python -m unittest discover -s tests` to check dates, duplicates, source links, empty inputs, cross-domain data and consistency across outputs. Use synthetic examples for issue reports. Remove personal information and private links before sharing. The renderer cannot automatically redact all free text.

The code, skill documentation and original examples are available under [Apache-2.0](LICENSE). See [NOTICE](NOTICE). The platform logo, third-party material and collected data are excluded. This project is independent and is not affiliated with Xiaohongshu.
