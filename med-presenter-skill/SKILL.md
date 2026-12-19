---
name: med-presenter-skill
description: 创建、优化或重构临床与生物医学科研汇报 PPT（支持完整科研答辩、文献精读 Journal Club、课题组周报与国际会议发言）。内置双套 16:9 9 版式母版——默认极简宽画布版（refined）与经典左侧身份时间轴版（classic）自由切换；默认采用「英文结论式主标题 + 文献原图优先复用 + 紫色框重点圈注 + 图下深蓝居中出处 + 右侧中文要点暗红高亮 + 口语化中文逐字讲稿」双语科研风格，支持国际会议全英文模式与一键批量定制汇报人母版。
---

# Med Presenter Skill（临床与生物医学科研汇报技能）

本 Skill 将临床/生物医学科研汇报的视觉母版、双语表达习惯、原图溯源原则与逐字讲稿写作沉淀为可复用规范，适用于 Claude Code、Antigravity、Cursor、Codex 等支持 Agent Skills 的 AI 助手。

> 设计参考：[hwzhou4a/scientific-presenter](https://github.com/hwzhou4a/scientific-presenter) 的模块化架构、原图优先与可编辑性保护原则。

---

## 1. 启动与任务规划（先对齐，再制作）

收到用户的论文、数据图表、研究大纲、原始草稿或已有 PPT 时，按以下顺序快速确认上下文；**已明确的信息直接复用，仅对缺失的关键约束提问**：

1. **选择母版风格变体（Dual-Variant Master）**：
   - `refined`（**默认，极简宽画布版**）：移除左侧个人信息纵栏与尾页二维码/社交横幅，保留底部「院徽 + 单位栏」左对齐及封面/尾页右上双 Logo，封面与尾页大标题标准居中，正文可用宽度扩大至 `12.43 in`，最适合国际会议与通用学术汇报。对应母版 [assets/template_refined.pptx](assets/template_refined.pptx)。
   - `classic`（**经典左侧身份时间轴版**）：保留标志性左侧竖向身份时间轴（个人头像 + 姓名学位 + 三色节点）、底部单位栏、封面/尾页右上双 Logo 及尾页二维码/课题组横幅槽位，适合强调个人与课题组辨识度的国内答辩/组会。对应母版 [assets/template_classic.pptx](assets/template_classic.pptx)。
   - 用户只需在对话中声明“用 refined 版”或“用 classic 版”（或在 `presenter.local.yaml` 中设定 `template_variant`）即可随时切换。
2. **识别汇报场景（预设裁剪策略）**：
   - `full-research`（**默认，完整科研汇报 / 开题 / 中期 / 毕业答辩**）：使用完整主轴章节 `1 Introduction & Background` → `2 Questions & Outline` → `3 Results` → `4 Discussion` → `5 Summary & Prospect` → `6 Acknowledgments` → 尾页 Q&A；若会议或导师要求披露 AI 工具，可开启可选章节 `7 Declaration of generative AI and AI-assisted technologies`。
   - `journal-club`（**文献精读**）：精简为封面 → `1 Introduction & Background` → `2 Questions & Outline` → `3 Results` → `4 Discussion` / `5 Summary & Prospect` → 尾页 Q&A（默认跳过致谢与 AI 声明页，如需保留按用户要求开启）。
   - `lab-progress`（**课题组周报 / 阶段进展**）：精简为封面 → `2 Questions & Outline`（或上次遗留问题）→ `3 Results`（最新实验/生信进展）→ `5 Summary & Prospect`（下一步计划）→ 尾页 Q&A。
3. **确认语言模式**：
   - `bilingual`（**默认，中英双语模式**）：英文母版章节 + 英文结论式主标题 + 英文精简文献出处 + 右侧中文要点（关键机制/靶点/数字暗红加粗）+ 中文口语化逐字讲稿。
   - `en`（**国际会议全英文模式**）：所有正文要点与演讲者备注切换为精炼学术英文，保留母版视觉层级、重点高亮与出处规则。
4. **确认协作深度**（参考 `scientific-presenter` 协作分级）：
   - **托管模式**：用户说明“你直接定”时，简述拟定故事线、所选变体与页数后直接生成。
   - **关键节点确认（默认）**：先给出「逐页大纲（所选变体、章节、英文结论标题、拟放原图/数据、核心要点）」经用户确认后再生成 PPT 与讲稿。
   - **逐页精修**：按页核对标题措辞、原图裁剪、圈注位置与讲稿节奏。

---

## 2. 汇报人配置与母版加载

- **内置双母版**：
  - 默认：`assets/template_refined.pptx`（极简宽画布版，正文左边界 `x = 0.45 in`，宽 `12.43 in`）
  - 经典：`assets/template_classic.pptx`（左侧身份时间轴版，正文左边界 `x = 1.04 in`，宽 `12.01 in`）
- **个人/课题组定制**：若用户工作区存在本地配置（如 `presenter.local.yaml`）或已通过 [scripts/customize_template.py](scripts/customize_template.py) 生成了个人定制母版，**优先在用户对应变体的个人定制母版副本上制作**。
- **隐私与边界**：严禁将用户的个人邮箱、微信号/二维码、未发表数据或合作者私人信息回写进公共 Skill 目录；公开分享前必须完成脱敏检查。
- 详细双版本坐标、字体与 9 套版式说明见 [references/layout-and-master.md](references/layout-and-master.md)；汇报人一键定制方法见 [references/customization-guide.md](references/customization-guide.md)。

---

## 3. 核心硬性规范（默认强制执行）

以下 5 条规范同时适用于 `refined` 与 `classic` 两个版本，除非用户在当次对话中明确要求例外，否则**必须全部满足**：

### 规则 A：结论式英文主标题 + 清晰图文版式
- 每页正文只传递 **1 个核心科学结论**。
- 顶部主标题位于母版章节栏下方（`refined`: `x = 0.45 in, y = 1.24 in`；`classic`: `x = 1.04 in, y = 1.34 in`，左对齐），使用 **`20pt Bold Arial`**，撰写完整、有信息量的**结论式英文短句**（Assertion-Evidence 风格），避免空泛名词短语。
- 主体区域优先采用 **左图右文（60% / 40%）**、**双图并列对比** 或 **宽图居中 + 右上红字提炼标签** 三种版式，严禁密密麻麻纯文字堆砌。
- 每张外部文献图片或改编图正下方，**必须居中放置深蓝色精简文献出处**（`12pt Arial`，颜色 `#002060`，格式：`FirstAuthor, ..., et al. Journal Abbrev. Year.`）。

### 规则 B：中文要点暗红加粗高亮（克制精准）
- 双语模式下，右侧要点采用 2–4 条精炼中文短句（自然保留英文专业术语/基因名/通路名，如 `CRC`、`BRAF V600E`、`β-catenin-Notch1`）。
- 仅对**核心机制、驱动基因/靶点、关键表型或决定性数值**应用 **暗红加粗（`#C00000` Bold）**。
- **反模式禁止**：单条要点高亮比例不得超过 30%，禁止整句标红或多种鲜艳颜色混用。
- 详细写作范例与全英文模式映射见 [references/bilingual-and-notes.md](references/bilingual-and-notes.md)。

### 规则 C：紫色空心框圈注重点 + 白色遮罩清理多余标号
- 当复用的文献原图信息密度高、包含多组子图或热图/生存曲线时，使用 **无填充紫色空心矩形框（边框色 `#7030A0`）** 精准圈出需要听众第一时间关注的子图、关键靶点或异常区域。
- 若截取的文献原图角落残留了脱离上下文的原始子图字母（如 `a`、`B`、`Fig. 2c`），使用 **无边框白底矩形（`#FFFFFF`）** 干净遮盖，保持页面整洁且不破坏原图本体。

### 规则 D：每页正文自动配套口语化演讲逐字稿（Speaker Notes）
- 每一页正文幻灯片都必须在 PPT 的 **演讲者备注（Speaker Notes）** 中写入可直接照读的自然口语化讲稿（双语模式写中文，国际会议模式写英文）。
- 讲稿必须包含 **视线引导语**（如“大家看左侧这张源自……的经典折线图”、“如中图紫框所示”、“把视角拉回到原发肿瘤内部”），将听众注意力与画面元素绑定，并以一句自然过渡衔接下一页。
- 禁止把幻灯片右侧的 bullet 机械复制粘贴到备注里。

### 规则 E：原图优先复用 & 保持全要素可编辑
- 遵循 **复用优先于重绘**：论文/PDF/实验结果已有清晰高质量图表时，直接提取高分辨率原图或矢量片段放入幻灯片，**严禁为了统一配色而盲目重绘导致数据失真**。
- **全要素独立可编辑**：标题、右侧要点、文献出处、紫色高亮框、白色遮罩与新建统计图标签均须作为原生可编辑 PPT 元素保留，严禁整页导出为扁平图片再贴回 PPT。
- **克制动画**：默认静态展示；仅在单页存在明确先后揭示逻辑时，允许使用单一的单击「出现（Appear）」动画。
- 详细溯源与可编辑规范见 [references/citations-and-evidence.md](references/citations-and-evidence.md)。

---

## 4. 可选章节：生成式 AI 使用声明页（Section 7）

- 两套母版的 `slideLayout8` 均预置了 `7 Declaration of generative AI and AI-assisted technologies` 版式（默认将所用模型名称用 `#0061C8` 蓝色加粗突出）。
- **默认按需开启**：仅当汇报场合要求披露 AI 辅助情况时保留该页；否则在生成或导出最终汇报稿时跳过该页，并确保可见章节顺序连贯。

---

## 5. 按需查阅参考文档（Progressive Disclosure）

| 任务需求 | 参考文档 |
|---|---|
| 查看 `refined` 与 `classic` 双版本母版坐标、字号、色板与版式 | [references/layout-and-master.md](references/layout-and-master.md) |
| 撰写英文结论标题、中文红字要点、逐字讲稿或切换全英文模式 | [references/bilingual-and-notes.md](references/bilingual-and-notes.md) |
| 处理文献原图、紫框/白块标注、出处格式与数据真实性校验 | [references/citations-and-evidence.md](references/citations-and-evidence.md) |
| 修改汇报人信息、切换变体、更换头像/校徽/邮箱或调整个人习惯 | [references/customization-guide.md](references/customization-guide.md) |

---

## 6. 交付前质量检查（Check Before Delivery）

完成 PPT 生成或修改后，必须依次执行：

1. **运行自动化质检脚本**（若本地环境支持 Python）：
   ```bash
   python scripts/check_deck.py path/to/output.pptx
   ```
   脚本会自动识别 `refined` / `classic` 变体，核对母版版式、标题/出处色值、红字比例、Speaker Notes 完整性及残留占位符。
2. **叙事连贯性通读**：仅按顺序通读所有可见页的英文主标题，确认逻辑链条完整顺畅。
3. **证据与视觉自检**：确认每张外部图表下方均有对应 `#002060` 文献出处、未捏造任何数据、紫框/白块未遮挡关键标注，并向用户清晰说明所采用的变体（`refined` 或 `classic`）、场景预设与待替换原图清单。
