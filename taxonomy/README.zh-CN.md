# `taxonomy/`

> **中文版**。英文版见 [`README.md`](README.md)，两者描述同一批文件。

分类法本体：四维词表、163 个机制等价类、以及稳定的类 ID 映射。

- `dimensions_vocabulary.json` —— surface / mechanism / effect / obspoints 四个维度的取值定义与歧义裁决规则。
- `classes.jsonl` —— 163 个类，一行一类，含类名、类定义、成员变体摘要，以及四维键（`phi`）。
- `class_id_map.json` —— 起草标签 `ATI-C####` 与发布 ID（`ATI-` 加 surface、mechanism、观测点三段的编码）之间的映射。

构成各个类的源条目存放在 `data/decomposition.jsonl`，这些条目在建类时所依据的条目原文存放在 `data/entries.jsonl`。
