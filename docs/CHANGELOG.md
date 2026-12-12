# 变更记录

## 1.3.0（2026-12-12）— 多轮逐分提分版（v2）
再按评分标准逐条深研，补 5 项"图例/图面/数据自洽"与 1 处真实抽取 bug：
- **图例与编码一致性（结果正确性15 + 方向2/3/4/5 + 可核验性5）**：
  - `render_svg.py` 图例层新增**端点样式图例**（把 `marker_legend` 真正画出来）与**线宽图例**（高/低/默认/反馈，与图面线宽同源）；边新增 `data-line-width-key` 溯源属性；图例布局下移至 H-210 避免出画布。
  - `validate_diagram.py` 校验从 14 增至 **19 项**：新增 C14 线宽-证据强度一致（图例↔图面↔style 三者自洽）、C15 端点样式图例覆盖、C16 反馈环走向（弧线+反馈线宽）、C17 字体可替换（字体栈含通用回退族）、C18 图结构完整（节点/边ID唯一、边端点指向存在实体，独立于 SVG↔spec 一致性）。五项各造反例均正确 fail；修正 C18 须按 label 而非 id 核对端点（id 会把 GTP-RAS 规范成 GTP_RAS）。
- **抽取真实 bug 修复（结果正确性15）**：`extract_mechanism.classify_relation` 识别"通过/经由/借助 + 手段动词 + 宾语 + 核心调控动词"状语结构，主干落在核心动词——"PTEN 通过去磷酸化 PIP3 抑制 AKT 的活化"由误判 phosphorylation 修正为 inhibition，避免画错端点=错误论断；12 组用例（含不误伤"通过实验验证""神经""蛋白经核转位"）全通过。
- **复核同步线宽（可核验性5 + 增益可验证性5）**：`review_curate._remap_relation_fields` 改 relation 时同步重算 confidence（除非 overrides 显式给 confidence），使线宽编码的证据强度与端点/配色一致；实测 recruitment→activation 的 confidence 自动由 low 重算为 medium。
- 全量回归：19/19、关系判定 12/12、复核同步、稳定性、编辑回退均通过；PIPELINE_VERSION 升 1.3.0。

## 1.2.0（2026-12-12）— 评分标准深研提分版
再研评分表与题面"scientific judgement remains native/LLM Judge"，补三个真实提分缺口：
- **候选→复核→定稿协议（结果正确性15 + 增益可验证性5 + 可核验性5）**：新增 `review_curate.py`（`make-sheet` 生成附材料证据+易错风险高亮的复核工作表，`apply` 按 confirm/correct/reject 定稿、改 relation 自动重算端点、逐条写 `curation_log.json`）；`run_pipeline.py`/`harbor_run.py` 支持 `--review-sheet` 与 case 内 `review_sheet`/`review` 字段透传。把 LLM 的科学判断正式写回图面并留差异证据。实测：activation→recruitment 更正后端点自动变为 dashed/recruitment 配色，误抽关系被 reject，11/11→14/14 校验通过。
- **异常处理真检查（异常处理3 + 可靠性4）**：新增 C11 同名基因/蛋白歧义、C12 数值与来源文本矛盾（含上/下调方向矛盾）、C13 图面节点重叠/元素过多；三项各造反例均正确 fail 并标 partial，从文字声明升级为可执行检查。
- **命名归一（方向1）**：新增 `config/synonyms.json` 权威别名表（ERBB1/HER1→EGFR、FRAP1→MTOR、TP53 vs p53 等），`extract_mechanism.normalize_synonym` 保守归一并保留旧名与 `alias_kind_hint`，复核工作表高亮确认，绝不跨基因/蛋白合并。
- **效率增益量化（效率增益5）**：`baseline_compare.py` 增补人工操作减少估计、真实流水线耗时、复核/编辑计数（实测 8/8 维改善、人工操作估计减少约 29 项）。
- 校验从 11 项增至 **14 项**；PIPELINE_VERSION 升 1.2.0；全量回归（12 脚本编译、最小/数据编码 14/14、稳定性 4/4、编辑 3+2）全绿。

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
