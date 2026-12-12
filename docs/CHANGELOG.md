# 变更记录

## 1.1.0（2026-12-12）— 逐分对齐优化版
按交接说明 7 条优化指令 + 评分表逐分对齐，补齐五个真实缺口：
- **数据编码（方向4）**：`style_presets.data_encoding` 定义表达量→节点大小、p 值→填充深浅；`build_diagram._encode_data` 解析数值，`render_svg`/`render_preview` 绘制并输出 `data-encoded-*` 溯源；图例由同一配置生成；新增 **C10 数据编码真校验**（图例-图面-数据一致 + 数值必须有 `data_source`，无来源判 fail）；`evidence_map` 纳入数值溯源。实测：带数值样例 11/11 通过，删来源后 C10 fail。
- **使用增益证据**：新增 `baseline_compare.py`，在同一机制上生成 naive 平铺基线 vs Skill 产物，从实际文件计算 8 维客观差异（实测 8/8 改善）。
- **运行稳定性证据**：新增 `stability_test.py`，线性/分支/反馈环/多区室 4 拓扑×2 次运行，校验pass+可编辑+重复指纹一致（4/4 通过）。
- **生态资源**：新增 `assets/glyph_library.md`（图元库）、`assets/layout_templates.md`（布局模板）、`examples/case_bank/`（可复用题集）、`docs/innovation_evidence.md`（创新边界与证据）。
- **逐分对齐**：新增 `SCORE_ALIGNMENT.md`，逐条列出得分点→脚本→自检→产物证明，并如实标注平台案例未本地实测等边界。
- 校验从 10 项增至 **11 项**；PIPELINE_VERSION 升 1.1.0。

## 1.0.0（2026-12-12）
- 初版：生物机制图/通路图 Skill，围绕五个得分方向设计。
- 实体模型：kind（gene/protein/complex/cell_type/compartment/small_molecule）+ species + synonyms + entity_id + source_ref；基因斜体、蛋白正体。
- 关系语义：interaction_map 定义 activation/inhibition/binding/phosphorylation/ubiquitination/recruitment/translocation/expression/unknown → 端点/线型/颜色；定语陷阱与否定句降权。
- 布局：全局列（最长 forward 链）+ 区室泳道 + 跨膜标记 + 反馈弧；端点锚定在节点边界，标签移到泳道空白区。
- 可编辑源：原生 SVG 图元带 data-* 溯源，五图层分组，支持改标签重导出。
- 导出：PIL 生成 300dpi PNG/PDF + export_report（分辨率/色彩/字体）。
- 真校验 10 项（结构/节点溯源/边溯源/端点语义/图例一致/命名规范/区室跨膜/不确定性/导出/可编辑）。
- 编辑：9 类合法动作，8 类科学事实指令拒绝，版本快照 + unified diff + 回退。
- Harbor：探测 case.json（内嵌 mechanism / 材料路径 / 编辑指令 / output_contract），填 result.json 全字段。
- 自测：最小样例端到端 pass（12 实体/11 关系/4 泳道），规则抽取、编辑/拒绝/回退、Harbor 两种输入模式均验证通过。
