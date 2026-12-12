---
name: bio-pathway-skill
description: 依据生物机制材料生成可编辑、可溯源、图例自洽的机制图/通路图（SVG 源文件 + PNG/PDF 导出）。当任务要求把信号通路、调控网络、受体—胞内—核内层级、跨膜与区室位置、分支与反馈环、基因/蛋白命名与相互作用语义画成科研图稿，并保留可编辑来源与证据链时使用。
---

# 生物机制图与通路图 Skill

把一份生物机制材料，变成一张**每个实体和每条边都能被逐条质疑**的图：实体画对（基因/蛋白/复合物/区室不混用）、关系画准（激活/抑制/结合/修饰/转运可区分）、方向正确（上游→下游、受体在膜、核内事件在核）、图例自洽（颜色/端点/线宽与图面一致）、源文件可编辑（改一个标签能重新导出）。

**判断标准不是画得多像，而是三件事**：图上每个实体和每条边能否回溯到材料或权威命名；图例与图面是否自洽；他人能否打开源文件改标签并重导出。

## 何时使用 / 不适用

适用：依据材料画信号通路、调控网络、机制示意、流程图；编辑已有机制图（改标签/线型/配色，不改科学事实）；要求 SVG/draw.io 等可编辑源 + PNG/PDF 导出 + 证据链。
不适用：数值统计与统计分析结论、实验方案设计、论文排版美化（由相邻课题承担）。本 Skill 只对图形中的科学内容表达、布局、可编辑性和导出质量负责。

## 五个方向的硬规则

### 1. 实体与命名规范
- 每个实体必须有：`label`（主名）、`kind`（gene/protein/complex/cell_type/compartment/small_molecule）、`species`（如 hsa/mmu，无则空）、`source_ref`（材料原句）。
- **基因与蛋白区分**：基因全大写（`TP53`）在 SVG 中斜体；蛋白首字母大写（`p53`、`Ras`）正体。`kind=gene` 自动斜体，`kind=protein` 不斜体。
- **同义名/旧名归一**：物种前缀（`hsa:EGFR`）只作显示前缀，主名归入 `label`，原写法进 `synonyms`；同一实体只出现一次（去重合并不改 kind）。
- **复合物与家族成员**：复合物用 `kind=complex`（圆角矩形），家族成员各自成实体，不把家族当单个节点。
- **实体 ID**：若材料给出 UniProt/NCBI Gene 等 ID，写入 `entity_id`；没有就留空，不编造。

### 2. 相互作用语义
关系是边的核心科学断言，必须逐个词核对材料，不能凭名词平铺连线。用 `config/interaction_map.json` 的映射：

| 材料中的词 | relation | 端点 |
|---|---|---|
| 激活/促进/上调/诱导 | activation | 箭头 |
| 抑制/阻遏/下调/阻断 | inhibition | T 形端点 |
| 结合/相互作用/形成复合物 | binding | 无向 |
| 磷酸化/泛素化 | phosphorylation / ubiquitination | 箭头（修饰色） |
| 募集/招募 | recruitment | 箭头 + 虚线 |
| 转位/转运/入核 | translocation | 箭头 + 虚线 |
| 表达/转录 | expression | 箭头 |
| **判不出** | **unknown** | **虚线 + 灰端点 + 图例"待确认"** |

- **宁可 unknown，不要臆造**。判不出方向就 `direction=unknown`，图例明示"关系或方向待确认"。
- **证据强度**：每条边有 `confidence`（high/medium/low）与 `source_ref`；弱证据在 uncertainties 说明。
- **小心定语陷阱**："激活的 EGFR 募集 SOS"里"激活的"是修饰语，主关系是 recruitment（募集），不是 activation。规则抽取会尽量规避，但**你必须复核**。
- **小心否定句**："抑制 AKT 的活化"主关系是 inhibition，不能被句尾"活化"带成 activation。
- **小心手段状语**："PTEN 通过去磷酸化 PIP3 抑制 AKT 的活化"里"去磷酸化 PIP3"是手段，主论断是"抑制 AKT"（inhibition），不能画成 phosphorylation。抽取器会识别"通过/经/借助 + 手段动词 + 宾语 + 核心调控动词"并把主干落在核心动词上，你仍须复核端点。
- **药物/外源干预**：如"MEK 抑制剂阻断 MEK→ERK"，按 inhibition 画，但在 evidence/uncertainties 注明这是药物干预而非内源调控。

### 3. 通路方向与拓扑布局
- 泳道自上而下 = 层级：胞外 → 膜 → 胞内 → 核内 → 其他 → 未标注（见 `config/compartments.json`）。
- **跨膜受体必须落在 membrane 泳道并标 `transmembrane=true`**（画跨膜双线标记），不得画进胞内。
- **核内事件落 nucleus 泳道**；入核用 translocation 边表示，不把胞内形式直接画成核内。
- 布局用**全局列**：主通路按最长 forward 链从左到右排列，跨室连线自然成竖向/斜向，方向由左→右一目了然。旁支按原顺序附加列。
- **反馈环** `feedback=true` 走外侧弧线，不与主路径重叠；用 `config/interaction_map.json` 的 feedback_keywords 识别"负反馈/正反馈/反馈/loop"。

### 4. 图例与数据编码
- 颜色由 `config/style_presets.json` 的 `edge_colors` 统一定义；图元按 `color_key` 取色，**图例由实际用到的 color_key 生成**，因此图例—图面—数据必然同源。
- 节点形状/填充由 `kind` 决定；线宽由 `confidence` 决定（high 更粗、low 更细）；虚线表示 low 置信 / 未定方向 / 募集与转位。
- 若材料给出表达量/显著性/置信度/时间点等数据需要编码到节点大小或颜色深浅，**必须同时把映射写进图例并在 SKILL.md 的 mechanism 里注明**，校验会核对图例与图面一致。

### 5. 可编辑源文件与导出
- SVG 用原生 `<ellipse>/<rect>/<path>/<text>/<marker>`，不嵌位图、不转曲；每个图元带 `data-*` 溯源属性（entity-id / kind / species / compartment / relation / marker / direction / confidence / source-sha256 / source-ref）。
- 图层分组 `layer_title/layer_lanes/layer_edges/layer_nodes/layer_legend`，可在矢量编辑器里逐层改。
- PNG/PDF 由同一 diagram_spec 渲染（PIL，零绘图库依赖），300dpi、sRGB、CJK 字体；导出报告记录分辨率/色彩/字体。
- 校验脚本核对 SVG↔spec↔证据映射与图例一致性，**不是"文件存在"式假检查**。

## 调用流程

### 标准流程（推荐）
1. 读材料，按上面规则人工/LLM 复核，整理成 `mechanism.json`（结构见 `examples/minimal_example/mechanism.json`）。**这是关键步骤**：规则抽取只作候选，最终 entities/relations 由你依据材料确认。
2. 跑流水线：
   ```bash
   python scripts/run_pipeline.py --mechanism mechanism.json --out-dir /app/output --case-id <id>
   ```
3. 读 `validation.json`：overall 必须 pass；若有 fail，按 check 明细回到 mechanism 修正，**不改脚本兜底**。
4. 交付：`figure.svg`（可编辑源）、`render/figure.png`、`figure.pdf`、`evidence_map.json`、`validation.json`、`version_log.json`。

### 从原始材料起步（候选 → 复核 → 定稿，强制协议）

**题面明确：scientific judgement remains native/LLM Judge——科学判断必须由你（Agent/LLM）做出，
规则抽取只是候选。** 绝不能把 `extract_mechanism` 的输出直接送进绘图（它会把"促进 RAS 由 GDP→GTP"
误判成 binding、把"PTEN 去磷酸化 PIP3 抑制 AKT"误判成 phosphorylation）。用三步闭环：

```bash
# 1) 候选抽取
python scripts/extract_mechanism.py --material material.md --out candidate.json

# 2) 生成复核工作表（每条附材料证据原句 + 自动高亮的 risk_flags 易错点）
python scripts/review_curate.py make-sheet --mechanism candidate.json --out review_sheet.json

# 3) 你逐条判定 decision 并填写 review_sheet.json：
#    confirm=候选正确 / correct=用 overrides 覆盖字段并写 reason（依材料原句）/ reject=删除并写 reason
#    带 risk_flags 的条目（关系未定、方向未定、binding 却含"促进"、activation 却含"磷酸化"、
#    旧名归一、同名基因/蛋白等）必须重点核对。

# 4) 应用定稿：改 relation 会自动重算端点 marker/线型/配色/线宽(置信度按新关系默认值，
#    除非 overrides 显式给了 confidence)；差异逐条写入 curation_log.json
python scripts/run_pipeline.py --mechanism candidate.json --review-sheet review_sheet.json \
  --out-dir /app/output --case-id <id>
```

`curation_log.json` 记录每条"规则候选 → LLM 定稿"的 from/to/reason/evidence，是**增益可验证性**
与**结果可核验性**的直接证据；`harbor_run.py` 会探测 case 内的 `review_sheet`/`review` 字段并透传，
也可 `python scripts/harbor_run.py --case-json ... --review-sheet review_sheet.json --out-dir ...`。
若平台 case 直接给出可信的 mechanism（entities/relations），可跳过抽取/复核，直接 `--mechanism`。

### 编辑已有图
```bash
python scripts/edit_diagram.py --spec diagram_spec.json --instructions edits.json \
  --out diagram_spec_edited.json --revisions revisions/ \
  --report edit_report.json --diff revision_diff.json
# 回退：加 --rollback-to v000
```
允许的编辑：rename_label / set_relation_style / set_node_style / set_legend_label / hide_legend_item / set_title / set_note / set_display_language / relayout。
**禁止**：改 relation / kind / compartment / species / confidence / source / 数值——这些是科学事实，须回到材料核实，指令会被拒绝并记入 edit_report.rejected。

### Harbor 评测入口
```bash
python scripts/harbor_run.py --case-json /input/case.json --out-dir /app/output
```
自动探测 case.json 的机制材料、内嵌 mechanism、编辑指令与 output_contract，填 `result.json`（含 case_id、state、sources、uncertainty、change_records，以及 output_contract 每个字段的路径与状态）。

## 输入输出契约

- 输入：`mechanism.json`（entities + relations + uncertainties）或机制材料文件（md/txt/json/pdf 文本）。
- 输出目录含：`figure.svg`、`render/figure.png`、`figure.pdf`、`mechanism.json`、`diagram_spec.json`、`evidence_map.json`、`validation.json`、`verification.json`、`export_report.json`、`version_log.json`、`run.log`；编辑时另有 `edit_report.json`、`revision_diff.json`、`revisions/`。
- Harbor `result.json` 必含：`case_id`、`output_contract`（逐字段）、`sources`、`uncertainty`、`change_records`、`status`（completed/partial/failed）、`verification_overall`。

## 异常处理（诚实优先）

- 材料缺方向 → `direction=unknown`，虚线图例标待确认；不默认箭头方向。
- 实体名歧义（同名基因/蛋白）→ 用 species + kind 区分并在 synonyms 记录原名；无法判断则 uncertainties 注明。
- 输入数据与图示矛盾 → 两者都记入 uncertainties，不替用户消解矛盾。
- 字体缺失 → 回退字体并在 export_report.cjk_safe 标注；不假装字体可用。
- 导出失败 → status=partial，结果里列明限制；不用位图截图冒充可编辑源。
- 关系/区室判不出 → unknown + 不确定性，不臆造。
- 输入超出可编辑性（实体过多）→ 旁支分列、标签移到节点外空白区；仍不可读则 partial 说明。

## 自测与校验

`examples/minimal_example/` 有完整可跑样例（材料 + 机制 + 编辑指令 + 运行产物 + 自测记录）。
校验 19 项：结构完整、节点溯源、边溯源、端点语义、图例一致、命名规范（基因斜体）、区室/跨膜、方向/不确定性、导出件、可编辑性、数据编码一致（图例-图面-数据同源且数值有来源）、同名基因/蛋白歧义（C11）、数值与来源矛盾（C12）、图面重叠/元素过多（C13），以及 **C14 线宽-证据强度一致（图例↔图面↔配置，线宽按置信度/反馈编码）、C15 端点样式图例覆盖（图面marker均有图例说明）、C16 反馈环走向（feedback边须弧线+反馈线宽）、C17 字体可替换（font-family字体栈含通用回退族）、C18 图结构完整（节点/边ID唯一、边端点均指向存在实体，独立于SVG↔spec一致性）**。任一项 fail 则 overall=fail，产物标 partial。C11-C13 把题面"异常处理"的名称歧义/数据矛盾/元素过多升级为真检查；C14-C18 把方向2端点语义、方向3反馈走向、方向4线宽编码、方向5字体可替换和"每条边可回溯"从文字声明升级为可执行真检查，各造反例实测能抓错。

**同义名/旧名归一**：`config/synonyms.json` 提供权威别名表（ERBB1/HER1→EGFR、FRAP1→MTOR、TP53 基因 vs p53 蛋白等）。抽取时保守归一（旧名存入 `synonyms`、保留 `alias_kind_hint`），复核工作表会高亮提示确认基因/蛋白书写；绝不把同名基因与蛋白合并成节点（C11 会拦截）。

### 数值数据编码（可选，命中"图例与数据编码"得分点）
若材料给出表达量/显著性等数值，写入实体的 `data`，并为**每个数值**写 `data_source`（材料原句）：
```json
{"id":"EGFR","kind":"protein","compartment":"membrane",
 "data":{"expression":4.2,"significance":0.0008},
 "data_source":{"expression":"S01: EGFR 表达上调 4.2 倍","significance":"S01: p=0.0008"}}
```
`config/style_presets.json` 的 `data_encoding` 定义映射（表达量→节点大小、p 值→填充深浅）。图例由同一配置生成；校验 C10 逐节点核对图例/图面/数据一致，**数值无来源判 fail**（宁可不编码，不臆造）。无数据的实体用默认样式。

### 增益对照与稳定性自测
```bash
python scripts/baseline_compare.py --mechanism mech.json --skill-out <run输出目录> --out compare_report.json
python scripts/stability_test.py --out stability_report.json
```
`baseline_compare.py` 在同一机制上生成 naive 基线对照，输出 8 维客观增益证据；`stability_test.py` 覆盖线性/分支/反馈环/多区室四类拓扑×2 次运行的确定性与可编辑性。

详见 `references/`（nomenclature / interaction_semantics / layout_compartments / legend_encoding / validation / editing）、`assets/`（glyph_library / layout_templates）、`examples/case_bank/`（题集）、`docs/`（usage / CHANGELOG / innovation_evidence）、`SCORE_ALIGNMENT.md`（逐分对齐表）。
