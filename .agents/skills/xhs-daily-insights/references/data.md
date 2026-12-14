# 输入和输出 · Report contract

在工作区创建 UTF-8 JSON，使用本次任务的资料。下例为虚构记录。真实采样请删掉 `demo`，明确列出未覆盖的范围。

```json
{
  "date": "2026-09-12",
  "title": "阅读工具新版体验",
  "window": "2026-09-11 18:00 – 2026-09-12 18:00 UTC+08:00",
  "coverage": "模拟数据。仅展示一条正文和一条评论。",
  "keywords": ["阅读工具", "版本更新"],
  "demo": true,
  "records": [
    {
      "post_id": "p1", "kind": "post", "subject": "桌面版", "topic": "同步",
      "text": "两台电脑上的阅读进度终于一致了。",
      "sentiment": "positive", "reason": "明确肯定同步结果"
    },
    {
      "post_id": "p1", "kind": "comment", "subject": "移动版", "topic": "同步",
      "text": "移动版也支持吗？",
      "sentiment": "neutral", "reason": "询问支持范围，无明确褒贬",
      "region": "", "url": "", "review": false
    }
  ]
}
```

## Fields / 字段

- `date` is the local reporting date in YYYY-MM-DD. If a row has a `date` it must match. A publication date belongs in the sampling notes. `window` describes the actual sampling interval with time zone. `title` names the question. `coverage` documents limitations, including missing groups and whether comments were time-filtered. `keywords` is an optional list of queries. Set boolean `demo` only for a simulated batch.
- `records` can be empty. Each record needs `post_id` (local source identifier), `kind` (`post` or `comment`), `subject` (comparison group), `topic` (primary issue), `text` (minimal de-identified excerpt or paraphrase), `sentiment` and `reason`. Text fields are single strings of up to 4,000 characters. Use shorter excerpts in practice.
- Optional fields are `region`, `url` and boolean `review`. Unknown region and missing links may be blank. URLs must be HTTPS note pages on the main, www or mobile Xiaohongshu domain, with a path of `/explore/ID`, `/discovery/item/ID` or `/search_result/ID`. Parameters and fragments are discarded. Do not paste personal details or private links into other fields. The script cannot anonymize free text.
- Sentiment is `positive`, `neutral`, `negative`, `mixed` or `uncertain`. Uncertain records are always flagged. After human review, edit the JSON, update the reason and regenerate in a new directory.
- 同一 `post_id` 只留一条正文。评论按同一来源和归一空白后的文本去重；同帖同文的不同评论可能合并。若同一记录的正文、议题、对象、情感或理由冲突，先复核后生成。按不同笔记 ID 统计来源，不推算人数。
- `date` 是报告日期。`window` 是实际采样范围和时区，`coverage` 说明平台可见性、检索覆盖与缺失。若用户需要多个日报，分批生成。一个批次可包含多个发布时间，不能混用报告日期。

## Run / 执行

从技能目录调用，输入和输出均可传绝对路径。真实数据应留在技能目录外。默认输出三种格式，Excel 需要 `openpyxl`。只需要部分格式时用 `--formats`。新目录以用户指定路径为准。

```sh
python scripts/report.py /path/to/batch.json -o /path/to/new-report
python scripts/report.py /path/to/batch.json -o /path/to/english --lang en --formats md html
```

The output folder must not exist yet. Filenames start with the batch date. Use `--lang en` for English interface labels. Supplied text is not translated. Open the HTML file in a local browser. All records remain in that file even when a filter hides them. The workbook has a summary and a filterable sheet. The Markdown and Excel summaries rank up to three subject–topic pairs per polarity. The dashboard ranks topics across the current filter. Equal counts retain first-seen order.

## 验收

分别核对三份文件的有效记录数、去重数、复核数和正中负、混合、不确定五类合计。看板先看全量，再试一个对象筛选并展开依据。情感分母为当前筛选范围内的记录数，按组对比时分母为该组记录数。空集显示无样本。Markdown 和 Excel 汇总以“对象＋议题”计数，看板按当前筛选下的议题合计。看板筛选不会删掉文件中的其他记录。
