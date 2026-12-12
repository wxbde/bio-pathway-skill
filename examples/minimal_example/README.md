# 最小调用示例（教学示意，非任何正式案例）

本目录展示 Skill 的完整接口与流程，实体/关系为演示绘图流程而写，不代表对任何真实实验结论的断言。

## 文件
- `material.md`：示意机制材料（EGF–MAPK 通路）。
- `mechanism.json`：复核后的结构化机制（12 实体 / 11 关系，含区室、跨膜、反馈、不确定性）。
- `edit_instructions.json`：示例编辑指令（含 2 条应被拒绝的科学事实修改）。
- `run_demo/`：实际运行的文本产物（figure.svg / 各类 JSON 报告），**仅示意输出**，为 v1.2.0 生成的历史示例（validation.json 记 14 项）。PNG/PDF 二进制未随纯文本提交包附带，按下列命令用当前 v1.3.0 重跑即可重新生成 19 项校验与新的图例/线宽产物（export_report.json 记录了真实导出参数）。

## 复现
```bash
# 1) 审核后的机制 -> 完整流水线
python ../../scripts/run_pipeline.py --mechanism mechanism.json \
  --out-dir run_demo --case-id minimal-demo-01

# 2) 从原始材料规则抽取（候选，需复核）
python ../../scripts/extract_mechanism.py --material material.md --out extracted.json

# 3) 编辑（含被拒绝项）
python ../../scripts/edit_diagram.py --spec run_demo/diagram_spec.json \
  --instructions edit_instructions.json --out edited.json --revisions revisions/ \
  --report edit_report.json --diff revision_diff.json
```

## 预期
- run_pipeline 输出 `status=completed`、`validation overall=pass`（14/14）。
- figure.svg 为可编辑矢量源，每个图元带 data-* 溯源；render/figure.png 与 figure.pdf 为 300dpi 导出件。
- edit_diagram 应用合法编辑、拒绝改科学事实的指令，生成版本快照与 diff。
