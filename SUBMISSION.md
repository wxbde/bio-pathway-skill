# 提交说明 — 生物机制图与通路图 Skill

## 作品
`bio-pathway-skill` v1.0.0：依据生物机制材料生成可编辑、可溯源、图例自洽的机制图/通路图（SVG 源文件 + PNG/PDF 导出），并支持按指令编辑与版本回退。

## 提交材料清单
- `SKILL.md`：主说明（含 YAML frontmatter、五个方向硬规则、调用流程、异常处理）。
- `config/`：`interaction_map.json`（关系→端点语义）、`compartments.json`（区室布局）、`style_presets.json`（配色/线宽/图例）。
- `scripts/`：`common.py`、`extract_mechanism.py`、`build_diagram.py`、`render_svg.py`、`render_preview.py`、`validate_diagram.py`、`edit_diagram.py`、`run_pipeline.py`、`harbor_run.py`。
- `references/`：命名规范、相互作用语义、通路布局、图例编码、校验清单、编辑回退 六篇。
- `docs/`：usage.md、CHANGELOG.md。
- `examples/minimal_example/`：材料、机制、编辑指令、文本产物与自测记录（示意输出，非答案）。
- `GITHUB_URL.txt`：公开作品链接（第一行）。

## 评分点覆盖
- **实际效果 (40)**：读材料→定实体关系→定布局图例→出源文件导出件的完整闭环；实体/关系/方向/编码正确；10 项真校验保证可核验。
- **使用增益 (25)**：相对基础 Agent，把"名词平铺随手连线"变成规则化、可复核、图例自洽的图；规则抽取+复核流程减少重画轮次；最小样例与 Harbor 对照可复现。
- **创新增益 (15)**：关系词→端点语义的规则映射与定语/否定句陷阱规避；区室泳道+全局列布局+跨膜约束；图例-图面-数据同源校验；可编辑 SVG 图元级 data-* 溯源。
- **可靠体验 (10)**：线性/分支/反馈/多区室稳定产出；unknown 与 uncertainties 机制处理缺方向、命名歧义、数据矛盾、字体/导出失败；编辑动作白名单+科学事实拒绝。
- **生态贡献 (10)**：完整规范文档、图元/配色/关系映射等可复用资源、最小样例与 Harbor 契约。
- **GitHub (5)**：公开仓库链接见 GITHUB_URL.txt。

## 自测结论
最小样例端到端 10/10 真校验通过，含可编辑 SVG 与 300dpi PNG/PDF；规则抽取、编辑/拒绝/回退、Harbor 两种输入模式均验证通过。详见 `examples/minimal_example/self_test_record.md`。

## 依赖与限制
Python 3.9+ 与 Pillow（必需）；无需 matplotlib/cairosvg/网络。规则抽取为候选，正式结果须由 Agent 依据材料复核；不臆造数据、方向、区室或实体 ID。
