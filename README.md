# 文档说明

基于 Hugo 构建的静态博客，支持部署到 GitHub Pages 和阿里云 OSS。访问地址：[dbl2017.github.io](https://dbl2017.github.io/)、[blduan.top](https://blduan.top)。

## OSS HTTPS 证书自动续期

`.github/workflows/oss_certificate.yml` 会在 `main` 分支推送、每日定时及手动触发时检查 `blduan.top` 的线上证书。证书剩余有效期不超过 30 天时，使用阿里云 DNS 的 DNS-01 验证申请 Let's Encrypt 证书，并通过 OSS API 更新 `binlin-notes` Bucket 绑定的自定义域名证书，最后验证线上证书已生效。

在 GitHub 仓库的 **Settings → Secrets and variables → Actions** 中添加以下 Repository secrets：

- `ALIYUN_DNS_ACCESS_KEY_ID`、`ALIYUN_DNS_ACCESS_KEY_SECRET`：用于阿里云 DNS 自动添加和清理验证记录。
- `OSS_ACCESS_KEY_ID`、`OSS_ACCESS_KEY_SECRET`：用于查询并更新 OSS Bucket 的自定义域名证书。

建议为 DNS 和 OSS 分别创建权限受限的 RAM 用户。配置完成后可在 **Actions → renew OSS certificate → Run workflow** 手动触发；当前线上证书已过期，设置 Secrets 后应立即手动运行一次。GitHub 定时任务可能延迟启动，并非实时监控。

![主页示例图](README/主页示例.webp)

![文章内容示例图](README/文章内容示例图.webp)

## 相关文章推荐

推荐逻辑见 [related.html](themes/maupassant/layouts/partials/related.html)；功能开关和排除词配置见 [params.toml](config/_default/params.toml) 中的 `relatedRecommendations`。

### 候选与排序

- 候选文章必须与当前文章共享至少一项 `topics`、有效系列、关键词或有效标签。只推荐已发布的 `post` 文章；排除草稿、未来发布、过期文章、自身及重复项。
- `excludedTerms` 中的泛标签、宽泛系列和歧义词（如 `Linux`、`传输协议`、`filter`）不参与关键词、系列和标签匹配；显式指定的 `topics` 不受排除表影响。关键词会去除首尾空白、转为小写并去重。
- 排序分数为：共同主题数 × 120 + 共同关键词数 × 100 + 共同有效系列数 × 80 + 每个共同有效标签的 `80 / 包含该标签的候选文章数`。稀有标签权重更高；同分按标题（小写）和链接排序。分数仅用于排序，不代表语义相关概率。
- 最多展示五篇；无合格结果时不以同分类或最新文章补位。404 页面和非 `post` 页面不展示相关文章。

### 配置主题

可在文章 front matter 中添加 `topics`，无需修改既有 `tags` 或标签页：

```yaml
topics: [mqtt-tls]
```

`topics` 应使用精确主题（如 `http-cookie`、`linux-storage`、`gnu-make`），避免使用分类名或孤立的歧义词。关键词、系列和标签也应采用领域限定名称，例如 `make-filter` 与 `iptables-filter`。排除表不是语义模型，需随内容维护。

### 原生关联回退

将 `relatedRecommendations.enabled` 设为 `false`，可回退到 [config.toml](config/_default/config.toml) 中的 Hugo 原生关联规则：`keywords=100`、`tags=80`、`threshold=80`。该规则不使用日期索引，允许新文章并统一大小写；原生阈值不参与自定义算法。关闭自定义推荐不会删除新增的 `topics` 等元数据。

## 搜索建议

下拉建议由浏览器读取静态索引生成，不请求搜索服务。匹配和补位逻辑位于 [search-dialog.js](themes/maupassant/assets/js/search-dialog.js)。

- [RSS 模板](themes/maupassant/layouts/_default/rss.xml)生成的 `index.xml` 提供标题、描述、标签、摘要、链接和发布日期。输入词命中标题、描述、标签或摘要任一字段，即为直接匹配；描述和摘要中的 HTML 按纯文本匹配。
- 标题匹配优先于仅描述、标签或摘要匹配；标题以输入词开头的文章优先于其他标题匹配。同一优先级按发布日期从新到旧排列。
- 最多显示五篇。直接匹配达到五篇时不使用相关文章；不足五篇时，以排名最高的直接匹配文章为起点，从构建生成的 [index.related.json](themes/maupassant/layouts/index.related.json) 中补充相关文章。直接匹配始终保留在前面，并排除重复项。
- 没有直接匹配时不使用相关文章补位；相关文章不足以补满五篇时，显示实际可用数量，不以无关文章凑数。
