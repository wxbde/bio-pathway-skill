# 相互作用语义

## 核心原则
一条边就是一句科学断言。"促进"画成箭头、"抑制"画成 T 形端点、"结合"画成无向线、"磷酸化"用修饰色——端点画错等于给出错误论断。判不出就画成 unknown（虚线灰端点 + 图例"待确认"），绝不默认激活或默认方向。

## relation → 端点/线型/颜色
完整映射见 `config/interaction_map.json`。要点：
- activation（激活/促进/上调/诱导）：箭头，activation 色（蓝）。
- inhibition（抑制/下调/阻断）：T 形端点，inhibition 色（红）。
- binding（结合/互作）：无向，binding 色（灰）。
- phosphorylation / ubiquitination：箭头，modification 色（紫）。
- recruitment（募集/招募）：箭头 + 虚线，recruitment 色（橙）。
- translocation（转位/入核）：箭头 + 虚线，translocation 色（青）。
- expression（表达/转录）：箭头，expression 色。
- unknown：虚线 + 灰端点，图例标"待确认"。

## 常见误判（必须复核）
1. **定语当谓语**："激活的 EGFR 通过 GRB2 募集 SOS"——"激活的"修饰 EGFR，主关系是 EGFR→GRB2 的 recruitment，不是 activation。
2. **否定句的句尾词**："PTEN 抑制 AKT 的活化"——主关系 inhibition，不能被"活化"带成 activation。
3. **双重关系**："EGF 结合 EGFR，诱导其磷酸化"——两条边：binding（EGF–EGFR）+ phosphorylation（EGFR 自磷酸化，或 EGFR→下游）。
4. **药物干预**："MEK 抑制剂阻断 MEK→ERK"——inhibition 边 + uncertainty 注明外源干预。
5. **无向 vs 有向**：材料只说"A 与 B 相互作用/结合"→ binding 无向；说"A 激活 B"→ activation 有向。不要给结合边乱加箭头。

## 方向（direction）
- forward：材料有明确上下游/层级词（上游、受体、配体、胞外 → 下游、核内、效应），或实体区室层级可推出（膜→胞内→核）。
- reverse：材料明确反向（如"负反馈 X 抑制上游 Y"，此时用 feedback=true + inhibition，方向按边实际指向）。
- unknown：两者皆无。图例明示待确认。

## 证据强度（confidence）
high/medium/low；low 的边用更细线宽，并在 uncertainties 说明证据弱点。不要把推断当 high。
