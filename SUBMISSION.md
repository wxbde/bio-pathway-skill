# 提交说明 — 生物机制图与通路图 Skill

## 作品
`bio-pathway-skill` v1.1.0：依据生物机制材料生成可编辑、可溯源、图例自洽的机制图/通路图（SVG 源文件 + PNG/PDF 导出），支持数值数据编码、按指令编辑与版本回退，并提供增益对照与稳定性自测证据。

## 提交材料清单
- `SKILL.md`：主说明（含 YAML frontmatter、五个方向硬规则、调用流程、异常处理）。
- `config/`：`interaction_map.json`（关系→端点语义）、`compartments.json`（区室布局）、`style_presets.json`（配色/线宽/图例）。
- `scripts/`：`common.py`、`extract_mechanism.py`、`build_diagram.py`、`render_svg.py`、`render_preview.py`、`validate_diagram.py`、`edit_diagram.py`、`run_pipeline.py`、`harbor_run.py`、`baseline_compare.py`、`stability_test.py`。
- `config/`：新增 `style_presets.json` 的 `data_encoding`（表达量→节点大小、p 值→填充深浅）。
- `references/`：命名规范、相互作用语义、通路布局、图例编码、校验清单、编辑回退 六篇。
- `assets/`：`glyph_library.md`（图元库）、`layout_templates.md`（布局模板）。
- `docs/`：usage.md、CHANGELOG.md、innovation_evidence.md（创新边界与证据）。
- `examples/minimal_example/`：材料、机制、编辑指令、文本产物与自测记录；`examples/case_bank/`：可复用题集。
- `SCORE_ALIGNMENT.md`：评分点逐分对齐表（得分点→脚本→自检→产物证明）。
- `GITHUB_URL.txt`：公开作品链接（第一行）。

## 评分点覆盖
- **实际效果 (40)**：读材料→定实体关系→定布局图例→出源文件导出件的完整闭环；实体/关系/方向/编码正确；11 项真校验（含数据编码 C10）保证可核验，逐分证明见 SCORE_ALIGNMENT.md。
- **使用增益 (25)**：`baseline_compare.py` 在同一机制上客观对照 naive 基线 vs Skill 产物（8 维差异，实测 8/8 改善）；规则抽取+复核+局部编辑减少重画轮次。
- **创新增益 (15)**：关系词→端点语义映射与定语/否定句陷阱规避；区室泳道+全局列布局+跨膜约束；图例-图面-数据同源校验；数值编码带来源（无来源判 fail）；创新边界与证据见 docs/innovation_evidence.md。
- **可靠体验 (10)**：`stability_test.py` 线性/分支/反馈/多区室 4 拓扑×2 次运行 4/4 通过（校验pass+可编辑+重复指纹一致）；unknown/uncertainties 处理缺方向/歧义/矛盾；编辑白名单+科学事实拒绝。
- **生态贡献 (10)**：完整规范文档、图元库/布局模板/配色关系配置/题集等可复用资源、GitHub 公开分享。
- **GitHub (5)**：公开仓库链接见 GITHUB_URL.txt。

## 自测结论
最小样例端到端 11/11 真校验通过，含可编辑 SVG 与 300dpi PNG/PDF；数值编码样例 11/11 通过（4 节点编码），故意删来源后 C10 正确判 fail；增益对照 8/8 维改善、稳定性 4/4 拓扑通过；规则抽取、编辑/拒绝/回退、Harbor 两种输入模式均验证通过。详见 `examples/minimal_example/self_test_record.md` 与 `SCORE_ALIGNMENT.md`。

## 依赖与限制
Python 3.9+ 与 Pillow（必需）；无需 matplotlib/cairosvg/网络。规则抽取为候选，正式结果须由 Agent 依据材料复核；不臆造数据、方向、区室或实体 ID。
