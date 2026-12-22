# Filide Font

![Filide Font Hero Banner](images/hero-banner.png)

**Filide Font** 是一款受 Lucide 图标语言启发的圆头等宽编程字体（Rounded-Stroke Monospace），参考 Fira Code 的编程连字与 Console UI 体系设计，提供 **Variable Font（可变字体）**、**8 个静态字重（TTF + WOFF2）**，并内置真实的 OpenType `GSUB`（15 项特性：`liga` / `calt` / `zero` / `ss01`–`ss02` / `cv01`–`cv10`）连字、无限链式延伸与风格变体规则。

## 视觉预览

### 连字与链式延伸总览

![Filide Font Ligatures Showcase](images/ligatures-showcase.png)

### 代码编辑器实景效果

![Filide Font Code Preview](images/code-preview.png)

## 项目结构

```text
FilideFont/
├── VERSION                          # 统一版本源（2.6.0）
├── README.md                        # 说明文档
├── LICENSE                          # SIL Open Font License 1.1 (OFL-1.1) 许可证
├── requirements.txt                 # Python 依赖清单
├── .gitignore                       # Git 忽略规则
├── filide-font-specimen.html        # 单文件交互式预览页与动态连字引擎
├── .github/workflows/
│   └── release.yml                  # 推送 v* 标签时自动构建并发布 Release
├── images/                          # README 2× Retina 展示图
│   ├── hero-banner.png
│   ├── ligatures-showcase.png
│   └── code-preview.png
├── scripts/
│   ├── sync_overrides.mjs           # （可选）仅在修改 HTML 动态引擎后手动回写到 src/
│   ├── export_showcase_tokens.mjs   # 从 HTML 实时导出展示图 token 数据
│   ├── build.py                     # 构建 VF、8 个静态字重（TTF/WOFF2）及 JSON 元数据
│   ├── verify.py                    # 自动化校验（版本、步宽、gvar、WOFF2、字符块与 HTML 同步）
│   ├── render_readme_images.py      # 生成 README 2× Retina 高清展示图
│   └── package.py                   # 分目录打包发布压缩包 FilideFont-package.zip
├── dist/                            # 本地构建输出（由 Git 忽略）
│   ├── FilideFont-VF.{ttf,woff2}    # 可变字体（wght 300..700, slnt -10..0）
│   ├── FilideFont-Regular.{ttf,woff2}
│   ├── FilideFont-Italic.{ttf,woff2}
│   └── weights/
│       ├── ttf/                     # 8 个静态字重 TTF（Light..Bold + Italic）
│       └── woff2/                   # 8 个静态字重 WOFF2（网页字体）
└── src/filide_font/
    ├── constants.py                 # 网格、线宽、基线、中线 YC 与版本常量
    ├── geometry.py                  # 圆弧、圆角描边布尔合并、FILL 多边形与 SVG 工具
    ├── tiles.py                     # 109 个无限连字切片
    ├── ttf_builder.py               # TrueType 轮廓转换与 OpenType GSUB 编译
    ├── vf_builder.py                # 可变字体（gvar / fvar / avar）构建
    ├── proof.py                     # 可选校对图渲染
    ├── glyphs/                      # 894 个 Unicode 字符字形
    │   ├── letters_upper.py         # A–Z
    │   ├── letters_lower.py         # a–z
    │   ├── digits.py                # 0–9
    │   ├── symbols.py               # ASCII 标点与运算符
    │   ├── latin_ext.py             # Latin-1 扩展与常用排版符号
    │   ├── symbols_ext.py           # 数学符号、箭头、基础制表符、希腊字母
    │   ├── console_ui.py            # Powerline、键盘/技术符号、方块、进度条、八卦符号
    │   ├── programming_ext.py       # Braille (256)、阴影块、单双线制表符、上/下标、Powerline Extra、几何图形与补全希腊字母
    │   ├── v23_ext.py               # UI/圆角四花色、数学逻辑补充、分数标点与剩余 70 个制表符
    │   └── alternates.py            # 11 个 OpenType 风格变体字形（zero / ss01–ss02 / cv01–cv10）
    └── ligatures/                   # 147 组静态连字
        ├── helpers.py               # 紧凑排列、波浪、井号导轨等公共函数
        ├── base.py                  # 核心基础连字
        ├── extras.py                # Fira Code v6 补全连字
        ├── extended.py              # 扩展语义 / 冒号 / 井号 / 波浪 / 括号连字
        ├── dyn_overrides.json       # 内置于 src/ 的 48 组动态连字覆盖数据（构建无需 Node.js）
        └── overrides.py             # 加载内置 dyn_overrides.json 保持字形一致
```

## 字体度量（Metrics）

- **字体家族 / PostScript 名**：`Filide Font` / `FilideFont-Regular`
- **版本**：`Version 2.600`（`VERSION`: `2.6.0`）
- **字形总数**：`1162`（`894` 个 Unicode 字符、`147` 个静态连字、`120` 个链式切片与风格变体［`109` 切片 + `11` 独立变体］及 `.notdef`）
- **OpenType GSUB 特性**：`15` 项（`calt`、`liga`、`zero`、`ss01`、`ss02`、`cv01`–`cv10`）
- **可变字体轴**：`wght`（`300..700`，默认 `400`）× `slnt`（`-10..0`，默认 `0`），内置 8 个命名实例
- **静态字重（TTF + WOFF2）**：`Light`、`Regular`、`Medium`、`SemiBold`、`Bold`、`LightItalic`、`Italic`、`BoldItalic`
- **逻辑网格**：单字符 `12 × 24`（`SCALE = 50.0`）
- **单位与行高**：`unitsPerEm = 1000`，`ascent = 820`，`descent = -230`，`lineGap = 150`
- **大写高 / 小写 x 高**：`sCapHeight = 700`，`sxHeight = 450`
- **基础线宽**：逻辑网格 `1.6`（对应 `80` 字体单位，端点半径 `0.8`），统一采用圆头端点与圆角连接（`round` cap & join）
- **孤立圆点**：直径为线宽的 **1.36×**（SVG 预览页中以实心圆渲染，TTF 中同步使用 `r × 1.36` 实心圆轮廓）

## 字符集覆盖（894 个字符）

- **完整满格核心终端块**：
  - **Box Drawing（`U+2500`–`U+257F`）**：**128 / 128**（含单线、双线、圆角、粗线、虚线、单双混排与细粗混排）
  - **Block Elements（`U+2580`–`U+259F`）**：**32 / 32**（含 1/8–8/8 块与 `░ ▒ ▓` 阴影块）
  - **Braille Patterns（`U+2800`–`U+28FF`）**：**256 / 256**（标准 2×4 点阵，兼容 `btop` / `htop` / 终端图表）
- **Console UI 与 Powerline**：Powerline 分隔符（`      `）及 Extra 圆角/斜切（`     `）、键盘与技术符号（`⌘ ⌥ ⌃ ⌄ ⌤ ⎋ ⏏ ⌫ ⌦ ⌨ ⏎ ⇧` 等）、方块与状态框、带圈符号、进度条与 Spinner、八卦符号、几何图形与统一圆角四花色（`♠ ♣ ♥ ♦`）。
- **多语言与数学**：ASCII 95 字符、Latin-1 扩展（66）、常用大小写希腊字母（35）、上/下标（32）、常用分数与标点、数学/逻辑/集合运算符与补充箭头。

## 字形与连字设计亮点

- **纯正圆弧与克制笔画**：曲线与勾部均使用等半径圆弧或平滑三次贝塞尔曲线；取消 `I` 的衬线，采用单层 `a` 与柔和弧勾的 `i`/`j`/`l`/`t`；`S`/`s`/`$` 采用上小下大的平衡双圆比例。
- **连续平滑波浪与解析交点**：
  - `~` 长链在遭遇 `|`、`/`、`\` 时整段正弦波连续贯穿至障碍符中心 `xc`（统一过零相位，无挤出的半格小弧线）；
  - `->~`、`~<-`、`~~~>-`、`-~~~>-` 按整段归一化进度施加平滑衰减包络（`env = 1 - u^2.8`）；
  - `_/`、`/_`、`_\` 等跨轨道混连通过解析交点函数 `xAtY(y)` 计算准确停靠点，避免横线突出斜杠。
- **147 个编程连字**（2 字符 79 个 / 3 字符 62 个 / 4 字符 6 个）：
  - **2 字符（79 个）**：`!!`、`!=`、`!~`、`#!`、`##`、`#(`、`#)`、`#:`、`#=`、`#?`、`#[`、`#_`、`#{`、`$>`、`%%`、`&&`、`(#`、`({`、`**`、`*/`、`*=`、`*>`、`++`、`+=`、`+>`、`--`、`-=`、`->`、`-|`、`.-`、`..`、`.=`、`/*`、`//`、`/=`、`/>`、`/\`、`::`、`:<`、`:=`、`:>`、`;;`、`<$`、`<*`、`<+`、`<-`、`</`、`<:`、`<<`、`<=`、`<>`、`<|`、`<~`、`==`、`=>`、`=~`、`>:`、`>=`、`>>`、`?.`、`??`、`[|`、`\/`、`\\`、`]#`、`^=`、`__`、`{|`、`|-`、`|=`、`|>`、`|]`、`||`、`|}`、`})`、`~-`、`~>`、`~@`、`~~`
  - **3 字符（62 个）**：`!==`、`###`、`#_(`、`#{}`、`&&&`、`***`、`+++`、`---`、`-->`、`->>`、`-|>`、`...`、`..<`、`..=`、`///`、`:::`、`::<`、`::=`、`::>`、`:<:`、`<$>`、`<*>`、`<+>`、`<--`、`<->`、`</>`、`<::`、`<:<`、`<<-`、`<<<`、`<<=`、`<=<`、`<==`、`<=>`、`<|-`、`<|>`、`<||`、`<~>`、`=!=`、`=/=`、`=:=`、`=<<`、`=<=`、`==<`、`===`、`==>`、`=>=`、`=>>`、`>::`、`>:>`、`>==`、`>=>`、`>>=`、`>>>`、`___`、`_|_`、`www`、`||-`、`||=`、`||>`、`|||`、`~~>`
  - **4 字符（6 个）**：`####`、`<!--`、`<<==`、`<|||`、`==>>`、`|||>`
  - **特殊保留**：精确 3 个等号 `===` 保持三条平行横线，4 个及以上 `====` 才会切换为连续双横线长链；`~/` 与 `\~` 保留拆分以避免误连文件路径和转义符。
- **109 个无限链式切片**（`calt` 上下文替换）：支持任意长度的横线、等号、下划线和波浪链，并支持箭头及与障碍符组合的连续链式效果（如 `----->`、`=====>`、`<-----`）。
- **斜体下终端全高符号保持直立**：Box Drawing（`128`）、Block Elements（`32`）、Powerline/Extra 分隔符（`10`）与进度条片段（`6`）共 `176` 个全高终端字符在静态 Italic 与可变字体 `slnt=-10` 下均保持 `0°` 直立，确保跨行拼接无缝对齐。

## OpenType 特性（`zero` / `ssXX` / `cvXX`）

所有静态字重（Regular / Italic 等）与可变字体（VF）均内置以下 `15` 项 `GSUB` 特性（含 `calt` 与 `liga`）：

| 特性 | 作用字符 | 效果说明 | 字形名 |
| :--- | :--- | :--- | :--- |
| `zero` | `0` | 点状零（Dotted zero） | `uni0030.zero` |
| `ss01` | `0` | 空心零（无斜杠无圆点） | `uni0030.plain` |
| `ss02` | `a`、`g` | 双层 `a` 与双层 `g` | `uni0061.ss02`、`uni0067.ss02` |
| `cv01` | `0` | 空心零（复用 `ss01`） | `uni0030.plain` |
| `cv02` | `a` | 双层 `a`（复用 `ss02`） | `uni0061.ss02` |
| `cv03` | `g` | 双层 `g`（复用 `ss02`） | `uni0067.ss02` |
| `cv04` | `1` | 无底座极简 `1` | `uni0031.cv04` |
| `cv05` | `i` | 带衬线 `i` | `uni0069.cv05` |
| `cv06` | `l` | 无底勾直竖 `l` | `uni006C.cv06` |
| `cv07` | `4` | 开口 `4` | `uni0034.cv07` |
| `cv08` | `7` | 横杠 `7` | `uni0037.cv08` |
| `cv09` | `3` | 平顶 `3` | `uni0033.cv09` |
| `cv10` | `*` | 居中数学星号（`y = 11.0`） | `uni002A.cv10` |

在 VS Code 或 CSS 中启用示例：

```json
{
  "editor.fontFamily": "'Filide Font', monospace",
  "editor.fontLigatures": "'calt', 'liga', 'zero', 'cv05', 'cv06', 'cv08', 'cv10'"
}
```

```css
code {
  font-family: "Filide Font", monospace;
  font-feature-settings: "zero" 1, "cv05" 1, "cv06" 1, "cv08" 1, "cv10" 1;
}
```

## 本地构建、校验与打包

### 环境依赖

- **Python** 3.10+（推荐 3.11）
- **Node.js** 18+（用于从 HTML 动态引擎同步覆盖数据与展示图 token）

```bash
pip install -r requirements.txt
```

### 常用命令

```bash
# 1. 直接构建可变字体、8 个静态字重（TTF + WOFF2）并导出 JSON 元数据到 dist/（无需 Node.js）
python3 scripts/build.py

# 3. 自动化校验（版本元数据、步宽、gvar 覆盖率、WOFF2 文件头、字符块完整性、HTML 同步）
python3 scripts/verify.py

# 4. 分目录打包到 dist/FilideFont-package.zip
#    内部结构: fonts/variable/、fonts/static/{ttf,woff2}/、source/
python3 scripts/package.py

# 5. 重新导出最新 token 并渲染三张 2× Retina 展示图
python3 scripts/render_readme_images.py
```

## 预览页使用说明

直接用浏览器打开 `filide-font-specimen.html`（完全离线可用）：

- 在顶部文本框输入任意代码或符号，实时观察连字与无限延伸效果。
- 通过滑块自由调节 **字号**、**线宽**、**字距**、**颜色**，并支持一键开关 **连字**、**斜体** 与 **网格参考线**。
- 内置 **OpenType 特性** 交互开关栏（`zero`、`ss01`、`ss02`、`cv01`–`cv10`），实时渲染真实变体字形轮廓，并支持 **重置** 与一键 **复制 CSS**（`font-feature-settings`）。
- 支持按 **Console UI / 制表符 / 扩展符号 / 希腊 / 上下标 / Braille** 等分类快速筛选；点击任意字符或连字卡片可打开放大检查器（完整支持描边、圆点与 `FILL` 实心多边形），并支持复制或下载单字 SVG。

## 许可证

Filide Font 按 SIL Open Font License, Version 1.1（OFL-1.1）授权，保留字体名称为 "Filide Font"。许可证全文见 [LICENSE](LICENSE)。
