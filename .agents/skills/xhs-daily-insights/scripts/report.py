"""Render one reviewed Xiaohongshu sample batch into local, offline reports."""
import argparse
from collections import Counter
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unicodedata
from urllib.parse import urlsplit

FIELDS = "post_id kind subject topic text sentiment reason region url review".split()
LABELS = ("positive", "neutral", "negative", "mixed", "uncertain")
MESSAGES = {
    "zh": {
        "title": "小红书社媒日报", "sample": "样本记录", "sources": "来源笔记",
        "positive": "正向", "neutral": "中性", "negative": "负向", "mixed": "混合",
        "uncertain": "不确定", "post": "正文", "comment": "评论", "review": "待复核",
        "all": "全部", "none": "暂无样本", "missing": "未标明", "scope": "采样范围",
        "issues": "负向议题", "wins": "正向议题", "region": "发布地区", "open": "原帖",
        "query": "搜索摘要或依据", "compare": "对象与情感", "any": "所有对象",
        "detail": "样本明细", "sentiment": "情感分布", "topic": "所有议题", "count": "条",
        "removed": "去重条数", "keywords": "检索词", "caveat": "采样说明",
        "demo": "模拟数据", "note": "比例按当前样本条数计算，多条评论可能来自同一篇笔记。",
        "fields": "笔记编号 类型 对象 议题 文本摘要 情感 判断依据 发布地区 原帖链接 待复核".split(),
    },
    "en": {
        "title": "Xiaohongshu Daily Insights", "sample": "Observations", "sources": "Source posts",
        "positive": "Positive", "neutral": "Neutral", "negative": "Negative", "mixed": "Mixed",
        "uncertain": "Uncertain", "post": "Post", "comment": "Comment", "review": "Review",
        "all": "All", "none": "No observations", "missing": "Unknown", "scope": "Window",
        "issues": "Negative topics", "wins": "Positive topics", "region": "Published region",
        "open": "Source", "query": "Search text or reasons", "compare": "Sentiment by subject",
        "any": "All subjects", "detail": "Evidence", "sentiment": "Sentiment", "topic": "All topics",
        "count": "items", "removed": "Duplicates removed", "keywords": "Queries",
        "caveat": "Coverage", "demo": "Simulated data",
        "note": "Shares use the current observation count. Several comments may refer to one post.",
        "fields": ["Post ID", "Type", "Subject", "Topic", "Text", "Sentiment", "Reason",
                   "Region", "Source", "Review"],
    }
}


def clean(value, key, optional=False):
    if not isinstance(value, str):
        raise ValueError(f"{key} must be a string")
    value = " ".join(value.split())
    if (not value and not optional) or len(value) > 4000 or any(
            unicodedata.category(c) in ("Cc", "Cs") for c in value):
        raise ValueError(f"Check length or content of {key}")
    return value


def source(url):
    if not url:
        return ""
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.netloc.lower() not in
            ("www.xiaohongshu.com", "xiaohongshu.com", "m.xiaohongshu.com")
            or not re.fullmatch(r"/(?:explore|discovery/item|search_result)/[a-zA-Z0-9_-]+/?", parts.path)):
        raise ValueError("Use an HTTPS Xiaohongshu note URL or leave it blank")
    return "https://" + parts.netloc.lower() + parts.path.rstrip("/")


def normalize(batch):
    if not isinstance(batch, dict) or not isinstance(batch.get("records"), list):
        raise ValueError("Expected a JSON object with a records array")
    result = {k: clean(batch.get(k), k) for k in ("date", "title", "window", "coverage")}
    if date.fromisoformat(result["date"]).isoformat() != result["date"]:
        raise ValueError("Expected YYYY-MM-DD")
    keys = batch.get("keywords", [])
    if not isinstance(keys, list):
        raise ValueError("keywords must be an array")
    result["keywords"] = [clean(k, "keyword") for k in keys]
    result["demo"] = batch.get("demo", False)
    if type(result["demo"]) is not bool:
        raise ValueError("demo must be boolean")
    sources, ids, seen, rows = {}, {}, {}, []
    for i, raw in enumerate(batch["records"], 1):
        if not isinstance(raw, dict) or raw.get("date", result["date"]) != result["date"]:
            raise ValueError(f"Row {i}: invalid row or mixed reporting dates")
        r = {k: clean(raw.get(k, ""), f"{i}.{k}", k in ("region", "url"))
             for k in FIELDS if k != "review"}
        if r["kind"] not in ("post", "comment") or r["sentiment"] not in LABELS:
            raise ValueError(f"Row {i}: unknown kind or sentiment")
        if type(raw.get("review", False)) is not bool:
            raise ValueError(f"Row {i}: review must be boolean")
        r["review"] = raw.get("review", False) or r["sentiment"] == "uncertain"
        r["url"] = source(r["url"])
        pid = r["post_id"]
        if r["url"]:
            uid = r["url"].rsplit("/", 1)[-1]
            if ids.setdefault(uid, pid) != pid or sources.setdefault(pid, uid) != uid:
                raise ValueError(f"Row {i}: reconcile post_id and source before reporting")
        key = (pid, r["kind"], "" if r["kind"] == "post" else r["text"])
        if key in seen:
            old = seen[key]
            if any(old[k] != r[k] for k in ("subject", "topic", "text", "sentiment", "reason")):
                raise ValueError(f"Row {i}: conflicting duplicate, review labels or split sources")
            old["review"] |= r["review"]
            old["url"] = old["url"] or r["url"]
            old["region"] = old["region"] or r["region"]
            continue
        seen[key] = r
        rows.append(r)
    result.update(records=rows, removed=len(batch["records"]) - len(rows))
    return result


def columns(row, lang):
    t = MESSAGES[lang]
    return [t[row[k]] if k in ("kind", "sentiment") else
            (t["review"] if row[k] else "") if k == "review" else row[k] for k in FIELDS]


def overview(data, lang):
    t, rows = MESSAGES[lang], data["records"]
    counts = Counter(r["sentiment"] for r in rows)
    pairs = [(t["title"], data["date"]), (t["scope"], data["window"]),
             (t["keywords"], " · ".join(data["keywords"]) or "—"), (t["caveat"], data["coverage"]),
             (t["sources"], len({r["post_id"] for r in rows})), (t["sample"], len(rows)),
             (t["removed"], data["removed"]), (t["review"], sum(r["review"] for r in rows))]
    for key in LABELS:
        value = counts[key]
        pairs.append((t[key], f"{value} ({value/len(rows):.1%})" if rows else "0"))
    for label, group in [("negative", "issues"), ("positive", "wins")]:
        top = Counter((r["subject"], r["topic"]) for r in rows if r["sentiment"] == label)
        pairs.append((t[group], " · ".join(f"{s} / {topic} ({n})"
                      for (s, topic), n in top.most_common(3)) or "—"))
    return pairs


def heading(data, t):
    return (f"[{t['demo']}] " if data["demo"] else "") + data["title"]


def markdown(data, lang):
    t = MESSAGES[lang]

    def md(s):
        return re.sub(r"([\\|*_\[\]`~])", r"\\\1", escape(str(s), quote=False))

    def table(vals):
        return "| " + " | ".join(md(v) for v in vals) + " |"

    out = [f"# {md(heading(data,t))} · {t['title']} · {data['date']}", ""]
    out += [f"- **{a}**　{md(b)}" for a, b in overview(data, lang)]
    out += ["", t["note"], "", "## " + t["detail"], "", table(t["fields"]), table(["---"] * len(FIELDS))]
    for r in data["records"]:
        vals = columns(r, lang)
        vals[8] = ""
        cells = [md(v) for v in vals]
        if r["url"]:
            cells[8] = f"[{t['open']}]({r['url']})"
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def workbook(path, data, lang):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    t = MESSAGES[lang]
    book = Workbook()
    summary = book.active
    summary.title = t["title"]
    detail = book.create_sheet(t["detail"])

    def write(sheet, entries, widths):
        for j, width in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(j)].width = width
        for i, vals in enumerate(entries, 1):
            sheet.row_dimensions[i].height = 32 if i == 1 else 54
            for j, v in enumerate(vals, 1):
                cell = sheet.cell(i, j, v)
                if isinstance(v, str):
                    cell.data_type = "s"
                cell.font = Font(name="Calibri", size=11, bold=i == 1, color="FFFFFF" if i == 1 else "17283D")
                cell.fill = PatternFill("solid", fgColor="10213A" if i == 1 else ("EFF5FB" if i % 2 else "FFFFFF"))
                cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.freeze_panes = "A2"

    write(summary, [(t["title"], heading(data, t)), *overview(data, lang),
                    (t["sample"], t["note"])], [26, 90])
    write(detail, [t["fields"]] + [columns(r, lang) for r in data["records"]],
          [18, 15, 22, 22, 58, 16, 36, 16, 32, 16])
    detail.auto_filter.ref = detail.dimensions
    for i, row in enumerate(data["records"], 2):
        if row["url"]:
            detail.cell(i, 9).hyperlink = row["url"]
            detail.cell(i, 9).style = "Hyperlink"
    book.save(path)


def dashboard(data, lang):
    template = Path(__file__).resolve().parents[1] / "assets" / "dashboard.html"
    payload = json.dumps([data, MESSAGES[lang]], ensure_ascii=False).replace("<", "\\u003c")
    return template.read_text(encoding="utf-8").replace("@@LANG@@", lang).replace("@@DATA@@", payload)


def generate(batch, output, lang="zh", formats=("md", "xlsx", "html")):
    data = normalize(batch)
    if output.exists():
        raise FileExistsError("Choose a new report directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp) / "daily"
        folder.mkdir()
        for fmt in dict.fromkeys(formats):
            target = folder / f"{data['date']}-xhs.{fmt}"
            if fmt == "xlsx":
                workbook(target, data, lang)
            else:
                render = {"md": markdown, "html": dashboard}[fmt]
                target.write_text(render(data, lang), encoding="utf-8")
        folder.rename(output)
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("-o", "--out", type=Path, required=True)
    cli.add_argument("--lang", choices=MESSAGES, default="zh")
    cli.add_argument("--formats", nargs="+", choices=("md", "xlsx", "html"), default=["md", "xlsx", "html"])
    args = cli.parse_args()
    try:
        result = generate(json.loads(args.input.read_text(encoding="utf-8-sig")), args.out, args.lang, args.formats)
    except (ValueError, OSError, ImportError) as exc:
        cli.error(str(exc))
    print(f"{result['date']} | {len(result['records'])} observations | {result['removed']} duplicates | {args.out}")
