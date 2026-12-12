# 变更记录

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
