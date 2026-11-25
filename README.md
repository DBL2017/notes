# 文档说明

基于Hugo的静态博客，同时支持部署在Github Pages和阿里OSS，访问连接[dbl2017.github.io](https://dbl2017.github.io/)和[blduan.top](https://blduan.top)。

![主页示例图](README/主页示例.png)

![文章内容示例图](README/文章内容示例图.png)

## 相关文章

推荐逻辑位于 [related.html](themes/maupassant/layouts/partials/related.html)，开关和排除词配置位于 [params.toml](config/_default/params.toml) 的 `relatedRecommendations`。

1. 自动候选必须共享 `topics`、有效系列、关键词或有效标签至少一项。`excludedTerms` 中的泛标签、宽泛系列和歧义词（如 `Linux`、`传输协议`、`filter`）不参与关键词、系列和标签匹配；显式指定的 `topics` 不受此排除表影响。
2. 自动排序得分为：共同主题数 × 120 + 共同关键词数 × 100 + 共同有效系列数 × 80 + 每个共同有效标签的 `80 / 包含该标签的候选文章数`。稀有标签贡献更高；同分按标题（小写）、链接排序。分数仅用于排序，不代表语义相关概率。
3. 关键词统一去除首尾空白、转小写并去重。只推荐已发布的 `post` 文章，允许推荐新文章，排除草稿、未来发布、过期文章、自身及重复项。
4. 最多展示五篇，没有合格结果就隐藏，不用同分类或最新文章补位；404 和非 `post` 页面不展示相关文章。

搜索框输入可匹配的文章标题时，会优先展示该匹配文章及按相同得分排序的相关文章；若无关联结果，则保留标题匹配建议。

可在文章 front matter 中添加以下字段，无需修改既有 `tags` 或标签页：

```yaml
topics: [mqtt-tls]
```

`topics` 应使用精确主题（如 `http-cookie`、`linux-storage`、`gnu-make`），避免分类名和孤立的歧义词；其他参与匹配的关键词、系列和标签也应使用领域限定名称，例如 `make-filter` 与 `iptables-filter`。排除表不是语义模型，需要随内容维护。

将 `relatedRecommendations.enabled` 设为 `false` 可回退到第一阶段的 Hugo 原生关联规则：[config.toml](config/_default/config.toml) 中 keywords=100、tags=80、threshold=80，不使用日期索引，允许新文章并统一大小写。原生阈值不参与新算法；回退不会删除新增元数据。