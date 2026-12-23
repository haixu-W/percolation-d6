---
verdict: 全部 verified（8 条）——可进入投稿/正文流程
key_numbers: CiteScore 100/100 (A), verified 8/8, invalid 0, 复核 0 条（其中撤稿 0 条）
blocker: 无
next_action: 可直接 --export bibtex 导出参考文献
cite_holmes_version: 6.9.0
---

# 引用机械验证报告
- 验证器：verify_refs.py v6.9.0 · 模式：online
- ✅ 投稿前结论：全部 verified——可进入投稿流程

## CiteScore 置信度评分
### **100 / 100 · A 级**

- 总计 8 条：✅verified 8 · 🟡partial 0 · ⚠️unreachable 0 · ❌invalid 0 · ⏸unverified 0
- 计分：verified +10 / partial +4 / unreachable 0 / unverified −2 / invalid −8，满分 = 10 × 条数，归一化 0-100

| # | 标题 | 层级 | HTTP | 判定 | 说明 |
|---|---|---|---|---|---|
| 1 | Effect of dimensionality on the continuum percol | official | 403 | ✅ verified | DOI 元数据核验一致（相似度 1.00）；该文存在更正/勘误通告（Crossref/Retraction Watch（2014-10-16），通告 10.1063/1.48985 |
| 2 | Effect of dimensionality on the continuum percol | official | 403 | ✅ verified | DOI 元数据核验一致（相似度 0.95）；HTTP 403（站点拒绝或页面不存在）；着陆页反爬（HTTP 403），但 DOI 注册元数据核验一致——存在性已确认 |
| 3 | Erratum: ``Effect of dimensionality on the conti | official | 403 | ✅ verified | DOI 元数据核验一致（相似度 0.98）；HTTP 403（站点拒绝或页面不存在）；着陆页反爬（HTTP 403），但 DOI 注册元数据核验一致——存在性已确认 |
| 4 | Precise determination of the critical percolatio | official | 403 | ✅ verified | DOI 元数据核验一致（相似度 0.99）；HTTP 403（站点拒绝或页面不存在）；着陆页反爬（HTTP 403），但 DOI 注册元数据核验一致——存在性已确认 |
| 5 | Percolation of hyperspheres in dimensions 3 to 5 | official | 200 | ✅ verified | DOI 元数据核验一致（相似度 1.00）；HEAD 200；学界评价：被引 9 次（语境覆盖率 56%）；后续文献如是以引用：《Random site percolation w |
| 6 | Series expansion of the percolation threshold on | official | 200 | ✅ verified | DOI 元数据核验一致（相似度 1.00）；HEAD 200；学界评价：被引 12 次（语境覆盖率 67%）；后续文献如是以引用：《Improving convergence of |
| 7 | Precise determination of the critical threshold  | official | 200 | ✅ verified | DOI 元数据核验一致（相似度 1.00）；HEAD 200；学界评价：被引 ≥30 次（语境覆盖率 37%）；后续文献如是以引用：《Hubble, bubble, toil an |
| 8 | Precise determination of the void percolation th | official | 403 | ✅ verified | DOI 元数据核验一致（相似度 1.00）；HTTP 403（站点拒绝或页面不存在）；着陆页反爬（HTTP 403），但 DOI 注册元数据核验一致——存在性已确认 |

## 学界用法（引文语境）

后续文献如何使用该论文——语境是增强信号，绝不改变判定；覆盖率低属诚实边界。
| # | 被引 | 学界用法 |
|---|---|---|
| 5 | 9 | 例引「5720(43) [66].」——Random site percolation with complex nei |
| 6 | 12 | 用法分布 方法学×1；例引「We show the results for both GARM and Pruned-Enriched GARM on each plot, along with a guide for the 」——Improving con |
| 7 | 30 | 高影响引用 1；例引「29 [114], at the percolation temperature T p , and completes once P t reaches 0 .」——Hubble, bubble, toil and trouble: U |

## 能力边界矩阵

- ✅ 机械层已抓伪造类型：假 DOI（DOI.org 查无）；真 DOI 配假论文（错引/张冠李戴）；假 PMID（E-utilities 查无）；假 arXiv ID（官方 API 查无）；DOI↔PMID 拼接（两键各真但指向不同论文）；期刊名不符；作者名不符；真实但已撤稿（Crossref/Retraction Watch 撤稿库）；死链/不可达（自动附 Wayback 存档对照）；重复引用（URL/DOI/PMID 三键去重）；中文原题 vs 登记英文题名（v3.10 跨语言三级桥接核验）；克隆引用对（v3.10 同题不同 DOI / 同 DOI 不同题，成对警示）；整批伪装指纹（v3.11 清单画像：标识符近邻簇/年份集中/信源集中，人工抽查建议）；预印本已正式发表未引用（v3.11 arXiv→期刊版 DOI 升级提示，注记级）
- 🧠 仍需语义层把关：指向真实、可信页面的精心伪造——内容是否真支撑论断由模型的语义层判断（research_refs.json 的 semantic 字段），机械层不承诺捕获
- 🚫 不支持的输入：PDF/Word 文档直读（请先手工提取引用条目再投喂）；万方号/维普号等中文库专属编号（可经 URL 或标题间接核验）；网页所述事实本身的对错（机械层只验来源存在与一致性，语义层归模型/人工）

## 判定说明

- `verified`：可达 + 权威层(official/journal/preprint/media) + 字段完整 —— 可支撑正文结论
- `partial`：可达但社区/博客层来源，或字段缺失 —— 降级使用，结论需注明
- `unreachable`：抓取失败（404/超时/反爬）—— 不等于不存在，需人工打开复核
- `invalid`：无 URL/DOI 或格式错误 —— 不得进入报告
- 语义验证（来源是否支持论断）由模型完成，本报告只覆盖机械层


> 本文档由 cite-holmes 生成（[GitHub](https://github.com/docsor1212/cite-holmes) · [SkillHub](https://skillhub.cn/skills/indiv-sorsor/cite-holmes)）· 觉得有用欢迎 Star / 收藏
