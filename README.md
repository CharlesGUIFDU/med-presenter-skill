# med-presenter-skill

> 面向临床与生物医学研究者的开源 AI 科研汇报技能（Agent Skill）与双风格可定制 PPT 母版体系  
> [English Documentation](README_EN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

`med-presenter-skill` 将临床与生物医学科研汇报中沉淀的高效视觉母版、双语表达规范、文献原图复用纪律与口语化逐字讲稿（Speaker Notes）封装为标准化的 Agent Skill，并提供 **Refined（极简宽画布版，默认）** 与 **Classic（经典左侧身份时间轴版）** 两套完整母版供用户自由选择。

架构与科学保真原则参考了 [hwzhou4a/scientific-presenter](https://github.com/hwzhou4a/scientific-presenter)，可直接在 **Claude Code、Antigravity、Cursor、Codex** 等支持 `SKILL.md` 的 AI 工具中使用。

---

## 双版本母版任选（Refined vs. Classic）

安装一次即可同时拥有两套 16:9 9 版式母版，对话或命令行脚本一键切换：

| 特性 | **Refined 版（默认，极简宽画布）** | **Classic 版（经典左侧时间轴）** |
|---|---|---|
| 母版文件 | `assets/template_refined.pptx` | `assets/template_classic.pptx` |
| 左侧个人纵栏（头像/姓名/时间轴） | 已删去，释放更宽敞的图表排布区（宽 **`12.43 in`**） | 完整保留（头像 + 姓名学位 + 三色节点竖线） |
| 底部单位信息 | 保留「左下院徽 + 双行英文单位」，整齐左对齐 | 保留「左下院徽 + 双行英文单位」 |
| 右上角机构双 Logo | 保留在封面与尾页（正文页右上干净留白） | 保留在封面与尾页 |
| 封面与尾页排布 | **主标题、汇报人/导师栏及致谢/邮箱全部标准居中**；尾页已删去二维码与社交横幅 | 经典原版布局；尾页保留二维码与课题组横幅占位槽 |
| 推荐场景 | 国际学术会议、大会口头报告、通用开源模板 | 国内答辩、课题组会、强调个人与课题组名片感 |

---

## 核心特色

- **9 套临床科研标准章节母版**：Cover + 7 大科研章节（`Introduction & Background` → `Questions & Outline` → `Results` → `Discussion` → `Summary & Prospect` → `Acknowledgments` → 可选 `Declaration of generative AI`）+ 致谢问答尾页。
- **场景化智能裁剪**：以完整 7 章节为主轴，内置 `full-research`（完整答辩）、`journal-club`（文献精读）、`lab-progress`（课题组周报）预设。
- **「英标中点 + 中文逐字稿」双语学术风格**（支持一键切换 **`mode: en` 国际会议全英文模式**）：
  - 英文结论式主标题（`20pt Bold Arial`）
  - 优先直接复用高分辨率文献原图，全要素保持独立可编辑
  - 紫色空心框（`#7030A0`）圈注原图重点 + 白色遮罩清理多余子图标号
  - 图正下方居中深蓝（`#002060`）精简文献出处
  - 右侧中文要点配合暗红加粗（`#C00000`）精准高亮核心机制/靶点/数字
  - 每页正文自动写入带“看左图/右图”视线引导的口语化 Speaker Notes
- **一键无损批量定制双母版**：修改一份 `presenter.local.yaml`，一条命令即可生成专属的 `refined`、`classic` 或两套母版（自动替换姓名、单位、邮箱、主题色、院徽/Logo 等）。

---

## 仓库目录结构

```text
med-presenter-skill/
├── README.md                                  # 中文主说明文档
├── README_EN.md                               # 英文说明文档
├── LICENSE                                    # MIT 开源协议
├── .gitignore                                 # 忽略本地私人配置、真实照片与生成产物
└── med-presenter-skill/                       # 可直接安装的标准化 Skill 目录
    ├── SKILL.md                               # 核心 Skill 指令（双版本切换、场景预设、5 条硬性规范）
    ├── assets/
    │   ├── template_refined.pptx              # Refined 极简宽画布母版（默认）
    │   └── template_classic.pptx              # Classic 经典左侧时间轴母版（原版保留）
    ├── config/
    │   └── presenter.example.yaml             # 汇报人信息与个性化配置模板
    ├── references/
    │   ├── layout-and-master.md               # Refined 与 Classic 双版本坐标、字号、色板与版式规范
    │   ├── bilingual-and-notes.md             # 中英双语写作、暗红高亮纪律、四步逐字稿与全英文切换
    │   ├── citations-and-evidence.md          # 原图复用顺序、紫框/白块规范、#002060 出处与可编辑自检
    │   └── customization-guide.md             # 完整可修改清单与定制教程
    └── scripts/
        ├── requirements.txt                   # Python 依赖（PyYAML, lxml, Pillow）
        ├── customize_template.py              # 一键批量定制母版脚本（支持 --variant refined|classic|all）
        └── check_deck.py                      # 自动识别变体的 PPT 格式合规与隐私体检脚本
```

---

## 快速开始

### 1. 安装到你的 AI 助手
将仓库内的 `med-presenter-skill/` 子目录复制到对应工具的 Skills 目录即可：

- **Antigravity**：`~/.gemini/config/skills/med-presenter-skill/`（或当前项目的 `.agents/skills/med-presenter-skill/`）
- **Claude Code**：`~/.claude/skills/med-presenter-skill/`（或当前项目的 `.claude/skills/med-presenter-skill/`）
- **Cursor / Codex**：放入对应的 `.cursor/skills/` 或 `.codex/skills/` 目录

### 2. 一键定制你自己的汇报人母版（支持单版或双版同时生成）
```bash
cd med-presenter-skill
pip install -r scripts/requirements.txt

# 1) 复制配置模板为本地私有配置（已被 .gitignore 忽略，绝不会误传到 GitHub）
cp config/presenter.example.yaml config/presenter.local.yaml
# （Windows PowerShell：Copy-Item config/presenter.example.yaml config/presenter.local.yaml）

# 2) 编辑 config/presenter.local.yaml，填入你的姓名、单位、邮箱、主题色与 Logo 路径

# 3) 按需生成专属母版（三选一）：
python scripts/customize_template.py --variant refined --config config/presenter.local.yaml --output my_refined.pptx
python scripts/customize_template.py --variant classic --config config/presenter.local.yaml --output my_classic.pptx
python scripts/customize_template.py --variant all     --config config/presenter.local.yaml --output my_templates/
```

### 3. 对话调用示例
- *“用 `med-presenter-skill`（默认 `refined` 版）把这篇 CRC 论文做成 12 页 Journal Club 双语汇报，附中文逐字稿。”*
- *“用 `med-presenter-skill` 的 `classic` 经典版，按完整 7 章节（开启第 7 节 AI 声明页）帮我做毕业答辩 PPT。”*
- *“用 `med-presenter-skill` 的 `refined` 版 + `mode: en` 全英文国际会议模式，整理这组临床队列结果。”*

### 4. 交付前质检与公开脱敏检查
```bash
# 常规汇报质检（自动识别 refined / classic 变体）
python scripts/check_deck.py path/to/your_talk.pptx

# 公开分享/上传 GitHub 前的双母版严格隐私扫描
python scripts/check_deck.py assets/template_refined.pptx --public-audit --strict
python scripts/check_deck.py assets/template_classic.pptx --public-audit --strict
```

---

## 如何上传到你自己的 GitHub 仓库

### 前置准备
1. 登录 [GitHub](https://github.com/)，点击右上角 **`+` → `New repository`**。
2. 仓库名填写 **`med-presenter-skill`**，选择 **Public**，**不要**勾选 “Add a README file” 或 “.gitignore”（本地均已准备好），点击 **Create repository**。
3. 确认本机已安装 Git（终端运行 `git --version`）。

### 在终端执行推送命令（Windows PowerShell / macOS / Linux 通用）

```powershell
# 1. 进入本项目根目录
cd "C:\Users\Gui Runshan\Desktop\med-presenter-skill"

# 2. 推送前对双母版各做一次严格隐私体检（确保 Errors: 0, Warnings: 0）
python med-presenter-skill\scripts\check_deck.py med-presenter-skill\assets\template_refined.pptx --public-audit --strict
python med-presenter-skill\scripts\check_deck.py med-presenter-skill\assets\template_classic.pptx --public-audit --strict

# 3. 初始化本地 Git 仓库并提交
git init
git branch -M main
git add .
git status   # 再次确认列表中没有 presenter.local.yaml 或个人私有文件
git commit -m "feat: release med-presenter-skill with classic and refined master variants"

# 4. 关联你的 GitHub 远程仓库（把 <your-username> 替换成你的 GitHub 用户名）
git remote add origin https://github.com/<your-username>/med-presenter-skill.git

# 5. 推送到 GitHub
git push -u origin main
```

> 若之前已经 `git init` 并推送过旧版本，只需执行增量更新推送：
> ```powershell
> cd "C:\Users\Gui Runshan\Desktop\med-presenter-skill"
> git add .
> git commit -m "feat: add refined wide-canvas master variant with dual-variant switcher"
> git push
> ```

---

## 致谢与许可

- 本项目以 [MIT License](LICENSE) 开源，欢迎任何临床与生物医学研究者 Fork 并定制为自己的专属课题组汇报 Skill。
- Skill 工程架构、原图优先与可编辑性设计理念受 [hwzhou4a/scientific-presenter](https://github.com/hwzhou4a/scientific-presenter) 启发。
