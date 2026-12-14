# 采集与标注 · Sampling and labeling

## 先定义范围

把用户的问题写成一个可核对的简短说明。区分要追踪的对象（门店、版本、产品、活动、政策、城市等）与讨论议题（服务、可达性、成本、性能等）。没有对比对象时，用主题本身。不要自动排除价格、服务或其他任一类反馈。

- 例一：在两家虚构展馆间比较“预约”和“排队”。按展馆分组，按议题归类。
- 例二：观察一个开源工具新版发布后的“安装”“性能”“兼容性”。版本号可以是对象，操作系统可以作为额外上下文。
- 例三：只研究一个旅行目的地时，可按地点或活动分组。地点来自帖文内容，发布地区只用页面明确显示的地区。

## 从可见网页采样

1. 记录报告日期、起止时刻和时区，整理关键词及别名。每组先用中性检索词，再按必要的细分词补查。记录检索偏差，避免只用投诉词。
2. 打开用户能访问的小红书搜索页，逐个检索。若界面支持，按发布时间筛选。查看正文时间，分清“昨天”与“过去 24 小时”。日期不明且影响纳入时另记缺口。默认按入选笔记的发布窗口取样，评论来自查看时可见的讨论；若用户限定评论时间，单独核验。
3. 逐篇查看与问题相关的标题、正文和可见评论。记录短摘或不改变含义的概括，保留本地来源编号。评论紧随正文，同一来源沿用相同 `post_id`。正常滚动加载更多结果，优先覆盖还没有观察值的检索组。记录未能展开、缺时间或无法判断的情况。
4. 达到用户上限、已没有新结果、连续滚动两次没有新增的相关笔记或出现访问限制时结束。若未指定数量，可先取最多 20 篇笔记，每篇至多 5 条相关评论，清楚标明这是检索样本。不要补造条目，不能把样本比例外推到全平台。
5. 遇到登录提示、验证码、请求受限或访问中断时暂停。让用户通过网站正常完成所需操作，或询问是否改用用户提供的导出文件。不得采集凭据、绕开访问限制或自动操作其他账号。没有浏览器时，明确说明未执行在线采集。
6. 标题与正文合为一条。重复命中同笔记不重复入库。优先以站内可见的稳定内容 ID 去重，缺失时用同帖同类型规范化文本比对。不同帖的相同短评不能直接合并。只保留必要的来源路径；移除查询串、片段、昵称、个人主页、联系方式与可识别个人的细节。去参链接可能需要重新搜索。不要把个人信息写进摘要或理由。

## 逐条判读

先定评价对象，再用一句简短证据解释判断。评论可以换对象，不能直接继承正文情绪。每条记录只取一个主议题和一个标签。不能可靠拆分时标记复核。

| 标签 | 适用情况 | 示例 |
|---|---|---|
| `positive` | 明确肯定或推荐 | “字幕同步很准” |
| `negative` | 明确抱怨或反讽 | “又要重填一次，真省事” |
| `neutral` | 事实或无评价的信息询问 | “预约几点开放？” |
| `mixed` | 针对同一对象同时有正反评价 | “导览细致，但动线太绕” |
| `uncertain` | 指代、语境或反讽无法确认 | “还是那样” |

人工修正后更新 `sentiment` 和 `reason`，把 `review` 设为 `false`。不确定项自动进入复核。重点问题按负向样本计数，亮点按正向样本计数。混合评价、未知项独立展示。少数极端反馈需说明涉及几篇笔记，不能把一条笔记下的热议说成普遍现象。

## English checklist

Define a neutral query set and an explicit time window. Use an authorized browser to read public search results, check each post date and preserve its association with visible comments. The default window applies to posts. State whether comments are filtered separately. Stop at the requested limit, exhaustion, two consecutive scrolls without new relevant posts, or an access challenge. Without a target, sample up to 20 posts and 5 relevant comments per post. Record gaps. Remove personal identifiers and URL parameters. Label each observation independently as positive, negative, neutral, mixed or uncertain and supply a short reason. A discussion thread is one source even if it contains many comments.
