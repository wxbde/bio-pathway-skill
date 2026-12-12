# 自测记录（2026-12-12，本地环境）

> 说明：以下为 Skill 自测结果，用于证明接口与流程可用，不是任何正式案例的答案或得分。

## 环境
Python 3.13.14；Pillow / numpy / PyMuPDF / lxml 可用；无 matplotlib / cairosvg / reportlab。中文字体 `C:\Windows\Fonts\msyh.ttc`。

## 测试 1：最小样例端到端（标准流程）
- 输入：`mechanism.json`（12 实体 / 11 关系 / 4 泳道；含 EGF–EGFR 结合、RAS–RAF–MEK–ERK 磷酸化级联、ERK 入核、ELK1→FOS 表达、PTEN⊣AKT 负反馈、MEK 抑制剂药物干预）。
- 命令：`run_pipeline.py --mechanism mechanism.json --out-dir run_demo --case-id minimal-demo-01`
- 结果：`status=completed`，流水线 2.6s。
- 校验：`validation overall=pass`，**10/10 项通过**（C1 结构、C2 节点溯源、C2 边溯源、C3 端点语义、C4 图例一致、C5 命名规范、C6 区室跨膜、C7 不确定性、C8 导出、C9 可编辑）。
- 导出：`figure.svg`(约 20KB，可编辑矢量)、`render/figure.png`(2360×1520, 300dpi)、`figure.pdf`(300dpi)，色空间 sRGB、CJK 字体可用。
- 目视检查：主链 EGF→EGFR→GRB2→SOS→RAS→RAF→MEK→ERK→ELK1→FOS 从左到右清晰；跨膜受体 EGFR 在膜泳道带跨膜标记；ERK→ELK1 转位跨室正确；关系词标签在图面空白区可读；PTEN⊣AKT 反馈弧不压主路径；图例完整。迭代中修复了"每泳道独立排布导致跨室连线错位/标签压节点"的布局问题，改为全局列布局 + 边界锚点 + 标签移位。

## 测试 2：从原始材料规则抽取
- 命令：`extract_mechanism.py --material material.md --out extracted.json`
- 结果：16 实体 / 8 关系（候选）/ 27 条不确定性。
- 语义判定检查：EGFR→GRB2 正确判 recruitment（募集），RAF→MEK/MEK→ERK 正确判 phosphorylation（磷酸化），MEK⊣ERK 正确判 inhibition。
- 仍存在的规则局限：分句切分会把"SOS 促进 RAS 由 GDP 转换为 GTP"误判（"结合状态"干扰）。按设计由 Agent 逐条复核，机制中已明确提示；这正是"规则抽取是候选、科学判断由 Agent 依据材料"的边界。

## 测试 3：编辑 / 拒绝 / 回退
- 命令：`edit_diagram.py`（5 条指令：rename_label / set_title / set_relation_style 合法，set_relation / set_value 应拒绝）。
- 结果：applied=3，rejected=2（两条改科学事实的指令均被拒绝并记入 edit_report.rejected）。
- 版本快照 `v000_spec.json` + `revision_diff.json`（unified diff）生成；`--rollback-to v000` 回退成功。

## 测试 4：Harbor 运行时（两种输入模式）
- 模式 A（内嵌 mechanism + 编辑指令 + 自定义 output_contract）：`harbor_run.py` → `status=completed`，`verification=pass`，edit_applied=1；result.json 的 output_contract 字段（editable_source/png_preview/pdf_export/evidence_map/validation_report）全部填 `status=present` 并指向正确路径；sources 含 mechanism 与 case；change_records 记录证据映射/校验/可编辑源。
- 模式 B（材料路径，无内嵌机制）：`status=completed`，`verification=pass`，16 实体 / 8 关系 / 27 条不确定性；修复了相对材料路径解析（增加相对 Skill 根目录与 cwd 的候选）。
- 异常材料（"X 与 Y 相关联"单字母变量）抽取 0 实体，符合保守策略（单字母可能是变量，不臆造实体）。

## 结论
Skill 在最小样例上端到端可用：可编辑源 + 300dpi PNG/PDF + 10/10 真校验 + 证据映射 + 编辑/回退 + Harbor 契约均验证通过。规则抽取为候选、需 Agent 复核的边界已在 SKILL.md 明确。
