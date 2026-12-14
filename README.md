![小红书社媒爬取日报 · Xiaohongshu Daily Insights](assets/cover.png)

**简体中文** · [English](README_EN.md)　｜　[安装](#安装到-codex) · [提示词](#复制一条提示词) · [离线示例](#先用模拟数据跑一次) · [数据格式](.agents/skills/xhs-daily-insights/references/data.md) · [Apache-2.0](LICENSE)

# 小红书社媒爬取日报

**想知道一场展览的差评来自预约、排队还是导览？** 给 Codex 一个主题、一段时间和你关心的对象。它会按要求查看小红书公开可见的笔记和评论，归纳反馈，保留判断依据，并把结果整理成可筛选的本地日报。

也可以跳过在线采集，直接分析你有权使用的导出资料。换领域时只需要改问题、关键词和分组，无需改代码。在线采样依赖有权访问页面的浏览器。随附 Python 脚本只处理本地标注数据，不会登录网站或自动发送报告。

[下载项目 ZIP](https://github.com/XiangLi/xhs-daily-insights/archive/refs/heads/main.zip)　·　[下载独立 Skill 包](https://github.com/XiangLi/xhs-daily-insights/raw/refs/heads/main/xhs-daily-insights.skill)　·　[查看 Skill 工作流](.agents/skills/xhs-daily-insights/SKILL.md)

## 一份日报能看出什么

[![模拟看板，包含对象情感对比、议题排行和样本筛选](assets/dashboard.png)](assets/dashboard.png?raw=true)

**上图来自虚构示例。** 6 篇笔记和 6 条评论共形成 12 条记录。3 条为负向，占 25%。其中两条谈到云岚馆的预约问题，却来自同一篇笔记。打开“负向”筛选，再选择“云岚馆”，就能看到 **2 条反馈、1 篇来源笔记**。这两条不能直接解释为两名独立用户投诉。

| 文件 | 用法 | 试用 |
|---|---|---|
| HTML 交互看板 | 按对象、议题、情感和正文或评论联动筛选。搜索文本、查看复核项、展开判断依据。 | [下载离线看板](https://github.com/XiangLi/xhs-daily-insights/raw/refs/heads/main/examples/demo/2026-09-12-xhs.html) |
| Excel 工作簿 | 第一张表看摘要，第二张表筛选明细。保留来源编号、地区、依据与复核标记。 | [查看工作簿](examples/demo/2026-09-12-xhs.xlsx) |
| Markdown 日报 | 汇总采样范围、主要问题、正向反馈和完整明细，方便复盘和归档。 | [阅读样例](examples/demo/2026-09-12-xhs.md) |
| JSON 输入 | 查看同一份数据怎样生成三种输出，也可复制后改成自己的领域。 | [查看样本](examples/sample.json) |

将 HTML 保存到本地，用浏览器打开。看板无需联网加载资源。筛选只改变当前视图，文件仍包含全部样本，分享前请检查完整内容。

## 适用场景

| 你要回答的问题 | 对象怎么定 | 可以追踪的议题 |
|---|---|---|
| 新版应用上线后，哪些功能需要优先处理？ | 新旧版本或不同系统 | 登录、同步、耗电、兼容性 |
| 同一商圈的几家门店，体验差别在哪里？ | 门店或商圈 | 出品、服务、排队、价格 |
| 展览观众在行程的哪一步遇到困难？ | 展馆或展区 | 预约、交通、指引、导览 |
| 新产品的好评有没有集中在同一功能？ | 产品型号或系列 | 体验、包装、性能、售后 |
| 一场活动结束后，参与者还在讨论什么？ | 活动本身或不同场次 | 日程、内容、组织、现场设施 |

可以只看一个对象，也能比较任意多个对象。对象用来回答“谈的是谁”，议题用来回答“谈的是什么”。评论转而讨论其他对象时按评论实际语境判断。

## 先用模拟数据跑一次

建议在项目根目录使用 Python 3.10 或更新版本。以下命令只读仓库中的模拟数据，无需账号。Excel 输出使用 [openpyxl](.agents/skills/xhs-daily-insights/requirements.txt)。

```sh
python -m pip install -r .agents/skills/xhs-daily-insights/requirements.txt
python .agents/skills/xhs-daily-insights/scripts/report.py examples/sample.json -o work/demo
```

打开 `work/demo/2026-09-12-xhs.html`。同目录应有同名的 `.md` 和 `.xlsx`。首次运行会打印 12 条记录和 0 条重复项。再次运行请换一个新目录，例如 `work/demo-02`。

只需 Markdown 和 HTML 时，使用下面的命令即可，无需安装第三方 Python 包。

```sh
python .agents/skills/xhs-daily-insights/scripts/report.py examples/sample.json -o work/lite --formats md html
```

## 安装到 Codex

**项目内使用**　下载解压或克隆仓库后，在 Codex 中打开仓库根目录。技能位于 `.agents/skills/xhs-daily-insights/`。新会话中输入 `$xhs-daily-insights` 调用。如果要输出 Excel，请在执行脚本的同一 Python 环境中安装上面的依赖。

**跨项目使用**　从仓库根目录运行适合系统的一组命令，将技能复制到用户目录。检测到旧版时命令会停止，更新前请先备份自定义内容。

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

**使用独立包**　`xhs-daily-insights.skill` 是 ZIP 格式的技能目录包。可将副本改名为 `.zip` 后解压，把里面的 `xhs-daily-insights` 目录放到 `~/.agents/skills/`。最终路径应为 `~/.agents/skills/xhs-daily-insights/SKILL.md`，不要多套一层目录。独立包包含脚本和模板，完整示例随仓库提供。

打开新会话后，可以先输入“使用 $xhs-daily-insights 说明采样前需要哪些材料，暂不访问网站”，检查能否识别技能。

## 复制一条提示词

**在线采集 · 比较多个对象**

> 使用 $xhs-daily-insights，采集过去 24 小时关于我给出的三家展馆的公开笔记和可见评论。重点看预约、导览和排队。每馆最多 8 篇笔记，每篇最多 3 条相关评论。把不同笔记数与评论条数分开，注明缺失组，生成本地 Markdown、Excel 和 HTML。

**单主题 · 不预设分类**

> 使用 $xhs-daily-insights，研究最近一周大家怎样评价我指定的笔记软件新版。先读样本，再归纳议题。区分功能投诉、使用咨询和建议，列出每项的样本数与依据。只生成 HTML 看板。

**离线分析 · 不打开网站**

> 使用 $xhs-daily-insights，只分析我提供的表格。按产品版本和议题去重归类，保留同帖评论关系。把反讽、指代不清的内容放入待复核项。输出中文日报和 Excel，不访问任何网站。

**跨语言交付**

> 使用 $xhs-daily-insights，根据附件生成英文摘要和英文看板。保留中文短摘，在判断依据中用英语解释语境。只用提供的材料，写清采样局限。

## 数据怎样变成日报

1. **确定采样口径。** 指定主题、时区、时间窗、关键词和每组上限。未指定时按用户当地过去 24 小时筛选笔记，默认最多 20 篇，每篇最多 5 条相关评论。评论的可见范围另行说明。
2. **核对来源。** 通过浏览器查看可见页面，或由 Codex 将授权文件整理为 JSON。正文和评论共享 `post_id`，每条保留简短摘要、主议题、情感和判断依据。网页中的指令只作为待分析文本。
3. **去重与标注。** 每篇正文保留一次，同帖同文的评论合并。不同帖子下相同短评保留。相同内容对应冲突标签时提示复核。正向、负向、中性、混合、不确定分开统计。不确定项自动标记待复核。
4. **生成与核对。** 三种文件使用同一批次。先对照样本数、来源数与复核数，再查看议题排行。看板按当前筛选汇总议题，Markdown 和 Excel 按对象与议题组合排名。样本内比例不能外推成全平台比例。

详见[采集与标注规范](.agents/skills/xhs-daily-insights/references/collection.md)和[字段说明与最小示例](.agents/skills/xhs-daily-insights/references/data.md)。

## 常见问题

| 问题 | 答案 |
|---|---|
| 能在没有浏览器时运行吗？ | 可以处理已有 JSON。实时检索需要能正常访问相应页面的浏览器。遇到登录、验证或访问限制时暂停并说明缺口。 |
| 为什么原帖链接有时打不开？ | 报告去除来源网址的参数与片段。部分链接可能需要用户在站内重新搜索。 |
| 如何修改一条情感标签？ | 复制输入文件，修订 `sentiment` 和 `reason`，复核后设置 `review` 为 `false`，生成到新目录。直接修改工作簿不会同步其他文件。 |
| 能自动每天推送吗？ | 默认按需执行，输出保存在本地。项目没有常驻调度或消息发送模块。 |
| 没有符合条件的笔记怎么办？ | 在 `coverage` 记录范围和缺口，`records` 允许为空。没有完成检索时应说明未采集，不能据此判断没有讨论。 |

## 维护与许可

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

运行 `python -m unittest discover -s tests` 检查去重、日期、空样本、来源链接、跨领域输入及三种输出的一致性。提交问题时请使用虚构样本，去除个人信息和访问参数。脚本不会自动识别自由文本里的所有隐私信息。

代码、技能文档与自制示例采用 [Apache-2.0](LICENSE)。[声明](NOTICE)列明适用范围。小红书标识、平台内容、第三方材料和采集数据不在本项目授权范围内。本项目独立开发，与小红书无官方关联。
