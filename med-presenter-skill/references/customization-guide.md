# 模板改造与汇报人信息自定义指南（Customization Guide）

本指南专门回答三个核心问题：
1. **如何在 `refined`（极简宽画布版）与 `classic`（经典左侧时间轴版）之间选择与切换？**
2. **哪些地方你可以按个人习惯直接修改？**
3. **其他研究者拿到这个开源模板后，如何一键把汇报人信息、单位、头像、校徽与邮箱换成自己的？**

---

## 一、如何选择 `refined` 与 `classic` 版本？

- **选 `refined`（默认推荐）**：如果你需要参加国际学术会议、全院/跨学科大会发言，或者想要更宽敞的图表排版空间（正文宽度 `12.43 in`，无左侧个人栏和尾页二维码，封面与尾页文字居中对齐）。
- **选 `classic`（原版保留）**：如果你习惯展示强烈的个人与课题组学术名片（保留左侧头像、姓名学位、三色时间轴及尾页二维码/课题组横幅槽位）。
- **两套都要**：使用 `--variant all` 一次性从同一份 `presenter.local.yaml` 生成两套专属母版，按场合随手切换！

---

## 二、你可以自由修改的 6 大区域（改造清单）

| 改造层级 | 具体可修改内容 | 所在文件 | 适用版本 |
|---|---|---|---|
| **1. 汇报人身份与单位信息** | 英文全名/缩写、中文姓名、学位、双行英文单位、联系邮箱、封面导师与合作者 | `config/presenter.local.yaml` | `refined` & `classic` |
| **2. 徽标、Logo 与头像/二维码** | 左下角院徽、封面/尾页右上双 Logo（两版通用）；个人头像、尾页二维码/横幅（仅 `classic`） | `config/presenter.local.yaml` 的 `branding_images` | 按槽位自动匹配 |
| **3. 主题色与视觉细节** | 章节圆标主色（默认 `4874CB`）、要点高亮色（`C00000`）、原图圈注框色（`7030A0`） | `config/presenter.local.yaml` + `references/layout-and-master.md` | `refined` & `classic` |
| **4. 默认变体、场景与 AI 声明页** | 默认用 `refined` 还是 `classic`；默认 7 章节还是 Journal Club；默认双语还是全英文；AI 声明页开关 | `SKILL.md` 第 1/4 节 + `config/presenter.local.yaml` | `refined` & `classic` |
| **5. 个人写作与讲稿偏好** | 每页要点条数、红字高亮比例、逐字稿字数/口语风格、文献出处格式 | `references/bilingual-and-notes.md` & `citations-and-evidence.md` | `refined` & `classic` |
| **6. 章节名称与母版版式增删** | 修改 7 个章节的英文名称或新增自定义版式 | 用 PowerPoint/WPS 的「视图 → 幻灯片母版」编辑 `.pptx` | 按需编辑对应母版 |

---

## 三、一键批量替换汇报人信息（推荐方式：配置文件 + 脚本）

### 步骤 1：创建本地私人配置文件（已被 `.gitignore` 忽略）
```bash
cp config/presenter.example.yaml config/presenter.local.yaml
```
> Windows PowerShell 请运行：
> `Copy-Item config/presenter.example.yaml config/presenter.local.yaml`

### 步骤 2：编辑 `config/presenter.local.yaml`
填入你自己的姓名、单位、邮箱、主题色（如北大红 `94070A`、浙大蓝 `003F88`、协和绿 `005831`）与图片路径（留空则保持现有图片）。

### 步骤 3：按需生成 `refined`、`classic` 或两套母版

```bash
# 仅生成 refined 极简宽画布版（默认）
python scripts/customize_template.py \
  --variant refined \
  --config config/presenter.local.yaml \
  --output my_refined_template.pptx

# 仅生成 classic 经典左侧时间轴版
python scripts/customize_template.py \
  --variant classic \
  --config config/presenter.local.yaml \
  --output my_classic_template.pptx

# 一次性同时生成 classic 和 refined 两套个人母版
python scripts/customize_template.py \
  --variant all \
  --config config/presenter.local.yaml \
  --output my_templates/
```

脚本会无损保留全部 9 套母版的排版、居中/左对齐属性与裁剪关系，并自动跳过 `refined` 版不需要的头像/二维码槽位。

---

## 四、手动在 PowerPoint / WPS 中修改母版（备选方式）

1. 打开 `assets/template_refined.pptx` 或 `assets/template_classic.pptx`。
2. 进入顶部菜单 **视图（View） → 幻灯片母版（Slide Master）**。
3. 依次修改 9 张子版式中的左下角院徽、底部双行单位栏、封面/尾页右上双 Logo 与尾页联系邮箱（`classic` 版还需同步修改左侧头像与姓名栏）。
4. 关闭母版视图并另存为你的个人母版。

---

## 五、开源贡献与隐私底线

- 永远只在本地修改 `.gitignore` 已忽略的 `presenter.local.yaml` 与 `my_*.pptx`，不要把真实邮箱、个人二维码或未发表课题图 `git commit` 到公开仓库。
- 每次修改母版或准备推送到 GitHub 前，运行双母版隐私体检：
  ```bash
  python scripts/check_deck.py assets/template_refined.pptx --public-audit --strict
  python scripts/check_deck.py assets/template_classic.pptx --public-audit --strict
  ```
