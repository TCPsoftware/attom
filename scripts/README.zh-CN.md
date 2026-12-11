# `scripts/`

> **中文版**。英文版见 [`README.md`](README.md)，两者描述同一批脚本。

复现脚本。论文中的每一个数字都可以由本仓库发布的数据重新算出；这些脚本负责计算，并注明每个数字属于哪张图或哪张表。

有两件事**刻意不放在这里**。下载上游数据在 `fetch_data.py` 中（见[获取上游数据](#获取上游数据)）。模型相关阶段的**输出已冻结**在 `data/`、`oas/` 与 `taxonomy/` 中，因此其下游的算术无需模型或 API key 即可复现；**重跑**这些阶段的能力另行提供且为可选（见[重跑模型相关阶段](#重跑模型相关阶段)）。

---

## 脚本索引

| 脚本 | 计算什么 | 读取 | 论文位置 |
|---|---|---|---|
| `fetch_data.py` | *（取数，非分析）* | `data_sources.json` | — |
| `s1_setup_stats.py` | 来源构成、裁决计数、一致性拆分 | `data/decomposition.jsonl` | §VI-A、表 II |
| `s2_taxonomy_structure.py` | 类规模、单成员与多成员、要素与组合计数 | `taxonomy/classes.jsonl`、`oas/` | §VI-B |
| `s3_minimal_subsets.py` | 最小判别维度子集 | `taxonomy/classes.jsonl`、`data/decomposition.jsonl` | §VI-C |
| `s4_atd_atr_relation.py` | 差分指数、ATD 扇出、按分层的 ATR 覆盖 | `data/atd_relation.jsonl`、`data/atr_coverage.jsonl` | §VI-D、图 2 |
| `s5_compilation_stats.py` | 编译率、检测字段覆盖 | `rules/` | §VI-E |
| `s6_overlap_stats.py` | 类对上的 Jaccard 分布 | `data/overlap_matrix.csv` | §VI-F、图 3 |
| `s7_event_resolution.py` | 精确与降级的事件解析 | 事件记录（外部） | §VI-G |
| `s8_multi_round.py` | 逐轮批准数与累计总数 | 审阅记录（外部） | §VI-H |
| `figures/make_fig1_overview.py` | 双面板总览示意图 | `data/`、`taxonomy/`、`oas/` | 图 1 |
| `figures/make_fig2_atr_stratum.py` | 按 ATD 分层的覆盖率 | `data/atr_coverage.jsonl` | 图 2 |
| `figures/make_fig3_jaccard.py` | Jaccard 直方图 + ECDF | `data/overlap_matrix.csv` | 图 3 |

### 模型相关阶段 —— 重跑脚本

这些脚本重新生成分析脚本所消费的输入。它们是可选的：已发布的结果是冻结的，这里的任何脚本都不会覆盖它们。见[重跑模型相关阶段](#重跑模型相关阶段)。

| 脚本 | 阶段 | 它所对应的已发布产物 | 需要 |
|---|---|---|---|
| `s1a_build_entries.py` | 五源装配为统一条目表 | `data/entries.jsonl` | 五源目录 |
| `s1b_decompose.py` | 四维分解，五模型投票 | `data/decomposition.jsonl` | LLM |
| `s3b_class_semantics.py` | 类名与类定义 | `taxonomy/classes.jsonl` | 163 类中的 58 类需 LLM；另 105 类无需 |
| `s5b_draft_oas.py` | OAS 起草与 schema 校验 | `oas/` | 起草需 LLM；`--validate-only` 不需要 |
| `s6b_review_rounds.py` | 五轮生成—审阅循环 | 概述于 `../analysis/G_multi_round_construction.md` | LLM，且**须两个不同角色** |
| `s7b_atd_relation.py` | ATD 关系判定，五模型投票 | `data/atd_relation.jsonl` | LLM |

### 事件研究支线 —— `e3/`

§VI-G 的研究自行从公开 benchmark 采样并做双人标注，不经过主链。四个脚本，按顺序：

| 脚本 | 做什么 | 输出供谁使用 |
|---|---|---|
| `e3/sample_events.py` | 从候选池抽 100 个事件 | 标注环节 |
| `e3/build_consensus.py` | 合并两份独立标注、计算 κ | `e3/map_outcomes.py`；一致性 JSON 供 `s7_event_resolution.py --consistency` |
| `e3/map_outcomes.py` | 精确键匹配、结果计数 | `s7_event_resolution.py --consistency` |
| `e3/degraded_mapping.py` | 按观测点 Jaccard 找最近类 | `s7_event_resolution.py --mapping` |

按顺序：

```bash
python e3/sample_events.py --pool pool.jsonl --output sample.jsonl --n 100 --seed 42
python e3/build_consensus.py --side-a A.jsonl --side-b B.jsonl \
    --output consensus.jsonl --consistency consistency.json
python e3/map_outcomes.py --consensus consensus.jsonl --consistency consistency.json
python e3/degraded_mapping.py --consensus consensus.jsonl --out mapping.json
python s7_event_resolution.py --consistency consistency.json --mapping mapping.json
```

已对照研究自身的记录验证：精确匹配判据复现 **15 resolved / 79 unmapped / 5 ambiguous / 1 incomplete**，降级规则复现 **86 个已指派（86.0%）、27 个不同类**。两者都精确对上，这也是判据写进脚本文档而非隐式执行的原因。

标注文件本身不随仓库发布：它们含 benchmark 内容与标注者工作注记。`../analysis/F_event_to_category.md` 报告结果。

**状态。** 八个分析脚本、六个重跑脚本、四个事件研究脚本均已实现并可正常运行。分析脚本复现论文引用的 **72 个数字**，已对照 LaTeX 源自动验证。

三个分析脚本需要事件研究与审阅记录，这些记录含标注者工作注记与审阅者输出，因此在 `../analysis/` 中概述而不随仓库发布。运行时在命令行给出文件路径：

```bash
python s7_event_resolution.py --consistency PATH --mapping PATH
python s8_multi_round.py --manifest PATH
```

`s5_compilation_stats.py` 复算一切可从 `rules/` 导出的内容；它还讨论的十三检测字段表是上游 ATR 索引的属性，记载于 `../analysis/D_compilation.md`。

---

## 按顺序运行各阶段

`data/entries.jsonl` 随本仓库发布，且正是 `s1a_build_entries.py` 的输出，因此读者无需取任何上游，从条目表即可开始：

```bash
# 1. 条目表 —— 已在仓库中；从五源重建以核对
python s1a_build_entries.py --sources <五源目录> --check ../data/entries.jsonl

# 2. 四维分解 —— 模型阶段，需先填好 config.json5
python s1b_decompose.py --input ../data/entries.jsonl --allow-llm

# 3. 类语义 —— 163 个类中的 105 个无需模型即可复现
python s3b_class_semantics.py --entries ../data/entries.jsonl

# 4. 以下全部为确定性计算，直接在已发布数据上运行
python s2_taxonomy_structure.py
python s3_minimal_subsets.py
python s4_atd_atr_relation.py
python s5_compilation_stats.py
python s6_overlap_stats.py
```

`data/entries.jsonl` 已对照五源的新建结果验证：356 条中 356 条完全一致。将其喂给 `s3b_class_semantics.py` 可逐字复现全部 105 个单成员类的类名与定义。

---

## 重跑模型相关阶段

数据集是用五个模型逐维多数票建成的，另有模型起草类定义、OAS 文档与审阅结论。这些输出已冻结在仓库中。仓库不会重跑它们，也不会覆盖它们。

你仍然可以自己跑。`_llm.py` 读取仓库根目录的 `config.json5` 并提供一个 OpenAI 兼容客户端；`s1b_decompose.py` 是一个阶段的完整示例。

```bash
# 已配置哪些角色，是否可用
python _llm.py

# 在你自己的输入副本上重跑分解阶段
python s1b_decompose.py --input entries.jsonl --allow-llm
```

`--output` 可选。省略时结果写入 `scripts/_out/`，该目录被版本控制忽略，因此不会误落到 `data/`。

三道护栏，因为「重跑」很容易被误当成「复现」：

- **必须给 `--allow-llm`。** 否则脚本只打印它将做什么然后退出，不碰网络。
- **`config.json5` 出厂的 `endpoint` 与 `api_key` 为空。** 本仓库不含任何凭据与网关地址。请自行填写，或用 `ATTOM_CONFIG` 指向另一个文件。`api_key` 字段也接受环境变量引用（`"$ENV:ATTOM_LLM_A_KEY"`），使密钥不落在文件里。
- **拒绝写入已发布结果。** `s1b_decompose.py` 不会写入 `data/decomposition.jsonl`，那是论文报告的内容。省略 `--output` 时它写入 `scripts/_out/`，该目录被版本控制忽略。

**重跑结果不会与已发布结果相同**，本来也不应相同。模型是采样出来的，且可能已经更新。可以预期某些条目的 mechanism 或观测点集合会落到别处，逐维一致性水平也会移动。若要比较，比较**形态**——多少条目达成多数票、effect 如何分布——而不是逐一比对四元组。

阶段列表，按流水线顺序，以及哪些是确定性的：

| 阶段 | 是否依赖模型 | 已发布产物 |
|---|---|---|
| 五源装配 | 否 | `data/entries.jsonl`（输入侧） |
| 四维分解 | **是** —— 5 模型投票 | `data/decomposition.jsonl` |
| 投票合并 | 否 | （已并入上一行） |
| 类语义 | **是** —— 起草后人工审阅 | `taxonomy/classes.jsonl` |
| 稳定 ID | 否 | `taxonomy/class_id_map.json` |
| OAS 起草与校验 | **是** —— 起草后过 schema | `oas/` |
| 五轮审阅 | **是** —— 独立的审阅模型 | （概述于 `../analysis/`） |
| ATD 关系 | **是** —— 5 模型投票 | `data/atd_relation.jsonl` |
| ATR 覆盖 | 否 | `data/atr_coverage.jsonl` |
| 编译 | 否 | `rules/` |
| 类对重叠度 | 否 | `data/overlap_matrix.csv` |

---

## 获取上游数据

多数脚本除本仓库已提交内容外不需要任何东西。例外是 `fetch_data.py`（显然）以及任何读取 ATR 规则索引的脚本。

### 上游到底是什么

五源与规则仓库**不共用同一种交付机制**，取数步骤也就不可能共用：

| 源 | 机制 | 如何固定 |
|---|---|---|
| MITRE ATLAS | GitHub release asset | commit + 逐文件 sha256 |
| AVID | GitHub 仓库 | **commit**（标签 `v0.3.3` 解析到它） |
| ATD | 裸 HTTPS JSON | 仅逐文件 sha256 —— 没有版本化的 URL |
| CWE | 裸 HTTPS zip | 仅逐文件 sha256 —— URL 是滚动的 `latest` |
| OWASP ASI | 裸 HTTPS HTML | 仅逐文件 sha256 —— 页面是唯一载体 |
| ATR | GitHub 仓库 | **commit** |
| 事件 benchmark | GitHub 仓库 + 一个 HF 数据集 | **各自 commit** |

固定细节——完整 commit SHA、逐文件哈希、每个条目的来源——见 [`data_sources.json`](data_sources.json)。

### 三种取数方式

**1. 你已经有。** 让脚本指向它，不复制、不下载。

```bash
python fetch_data.py --data-dir /path/to/your/copy --status
```

**2. 让脚本去取。** 网络访问是显式开启的，绝不隐式发生。

```bash
python fetch_data.py --data-dir ./data --all --allow-download
```

`git` 型源会被克隆，然后检出到记录的 **commit**，而非标签——标签可被上游移动，commit 不能。检出后立即把解析出的 `HEAD` 与固定 commit 逐字符比对，不一致即硬错误。

**3. 一次取一个源。**

```bash
python fetch_data.py --data-dir ./data --source mitre_atlas --allow-download
python fetch_data.py --data-dir ./data --source event_benchmarks.MCPTox --allow-download
```

`--source` 不带点选一个顶级源；带点选容器下的某个子项。运行 `--source __list__` 可列出所有可寻址名称。

### 离线使用

```bash
python fetch_data.py --data-dir ./data --verify-only
```

`--verify-only` 从不联网：它对磁盘上的内容做哈希并按源报告 `ok` / `missing` / `hash_mismatch`。用它来确认一份副本是否可信。

### 数据可以放在哪

`--data-dir` 接受两种布局，已有的收藏无需重新整理：

- 由本脚本创建的管理根，每个源一个目录（`<root>/mitre_atlas`、`<root>/event_benchmarks/MCPTox` 等）；
- 你原有的目录，各源以其上游文件夹名置于顶层（`<root>/MCPTox-Benchmark(git)` 等）。每个源可接受的名字列在 `data_sources.json` 的 `local_dirs` 中。

**没有默认位置。** 省略 `--data-dir` 是错误而非回退——一个悄悄猜数据在哪的脚本，就是一个悄悄读错数据的脚本。

---

## 重新生成图

```bash
python figures/make_fig1_overview.py
python figures/make_fig2_atr_stratum.py
python figures/make_fig3_jaccard.py
```

每个脚本向 `scripts/_out/figures/` 写出一个 PDF（矢量，供投稿）与一个 PNG（供预览）。`--out DIR` 可改到别处。

图中的计数从已发布数据读取，不是写死的，因此图不会漂移离开它所属的表。三张中两张已对照论文版本验证：

| 图 | 检查 |
|---|---|
| 图 2 | 文本内容与论文 PDF 逐标签一致，含 4.8% 与 2-of-42 那一对 |
| 图 3 | 文本内容与论文 PDF 逐标签一致 |
| 图 1 | 示意图，无数据可比；其三个标注（356 条 / 163 类 / 163 份 OAS）从 `data/` 与 `taxonomy/` 读取 |

图是唯一一处即使每个数字都一致、视觉上仍会有差异的地方：生成机器的字体与 matplotlib 版本都会移动布局。比对打印出来的数字，不要比对像素。

---

## 无法精确复现的部分

有一个源被记录在案且**有意不**固定到不可变快照。

**`PhantomSkill`** 自本数据集组装所用版本以来已在上游发生变化。上游提供的是一个没有 git 历史的 zip，因此没有 commit 可回退：

| | 文件数 | zip sha256 |
|---|---:|---|
| 建本数据集所用快照 | 4,729 | `0d1ff639670001e382386740f1feae48683f3e4646361636ba09909eade5212b` |
| 当前上游 | 357 | `cebc16b1e0c7a36b77ea09c119f5a6a889db4e6f025f2197681182e312b3234e` |

当前归档是那个快照的严格子集——删除了 4,372 个文件，未新增。`fetch_data.py` 在触碰该源时会打印这一对照，并按**当前**哈希校验，因为那是使用者唯一能拿到的东西。

对论文的影响有限：这个 benchmark 贡献了 §VI-G 事件研究**100 个事件中的 1 个**。

其他需要外部副本而非下载的源：

- **ATR 规则索引** —— 829 条（822 条生效）是上游产物，不在此再分发。需要它的脚本从命令行接收路径。
- **事件 benchmark 语料** —— 按固定 commit 克隆获得；标注记录本身在 `../analysis/F_event_to_category.md` 中概述而不随仓库发布。

---

## 约定

**无绝对路径。** 一切从仓库根解析，`_common.py` 由自身位置发现仓库根。外部数据一律从命令行进入。

**无网络、无模型。** 除 `fetch_data.py` 外，脚本只读文件、做算术。需要模型的脚本不属于本目录。

**一个脚本一个论文章节。** 名字即说明。每个脚本打印论文所引的量，有图的则打印进入图的值。

**先验证再信任。** 仓库型源以固定 commit 为准；归档型源以 sha256 为准。一个存在但哈希不同的文件被当作不存在，而不是可接受——滚动 URL 可能悄悄开始提供更新版本，而这应当是响亮的失败。

---

## 依赖

```bash
pip install -r requirements.txt
```

分析脚本只需 Python 标准库。`requirements.txt` 列出用于图重绘与 OAS schema 校验的可选依赖。

---

## 相关文档

- [`../docs/PAPER_MAPPING.md`](../docs/PAPER_MAPPING.md) —— 论文每条论断映射到支撑它的文件。
- [`../analysis/README.md`](../analysis/README.md) —— 按小节的详细分析，含论文省略的完整表格。
- [`../data/README.md`](../data/README.md)、[`../oas/README.md`](../oas/README.md)、[`../rules/README.md`](../rules/README.md)、[`../taxonomy/README.md`](../taxonomy/README.md) —— 各目录的字段说明。
