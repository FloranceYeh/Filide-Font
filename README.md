# Filide Font

![Filide Font Hero Banner](images/hero-banner.png)

**Filide Font**（当前版本 **`v1.0`**）是一款受 Lucide 图标语言启发的圆头等宽编程字体（Rounded-Stroke Monospace），参考 Fira Code 的编程连字体系设计，并内置真实的 OpenType `GSUB`（`liga` / `calt`）连字与无限链式延伸规则。

## 视觉预览

### 连字与链式延伸总览

![Filide Font Ligatures Showcase](images/ligatures-showcase.png)

### 代码编辑器实景效果

![Filide Font Code Preview](images/code-preview.png)

## 项目结构

```text
FilideFont/
├── VERSION                          # 统一版本源（1.0）
├── README.md                        # 说明文档
├── LICENSE                          # GNU GPL v3 许可证
├── requirements.txt                 # Python 依赖清单
├── .gitignore                       # Git 忽略规则
├── FilideFont-Regular.ttf           # 构建输出（318 个字形）
├── filide-font-specimen.html        # 单文件交互式预览页与动态连字引擎
├── .github/workflows/
│   ├── build.yml                    # CI：自动同步、构建、校验字体与生成预览图
│   └── release.yml                  # CD：推送 v* 标签自动构建并发布 Release
├── images/                          # README 2× Retina 展示图
│   ├── hero-banner.png
│   ├── ligatures-showcase.png
│   └── code-preview.png
├── data/
│   ├── dyn_lig_overrides.json       # 从 HTML 动态引擎导出的覆盖数据（48 组）
│   ├── glyphs_data.json             # 95 个 ASCII 基础字形 SVG 数据
│   ├── ligatures_data.json          # 147 组静态连字 SVG 数据
│   └── showcase_tokens.json         # README 展示图渲染数据（由脚本实时导出）
├── scripts/
│   ├── sync_overrides.mjs           # 从 HTML 提取动态连字覆盖到 data/
│   ├── export_showcase_tokens.mjs   # 从 HTML 实时导出展示图 token 数据
│   ├── build.py                     # 一键构建 TTF 并导出 JSON 元数据
│   ├── render_readme_images.py      # 生成 README 2× Retina 高清展示图
│   └── package.py                   # 打包发布压缩包 FilideFont-package.zip
└── src/filide_font/
    ├── constants.py                 # 网格、线宽、基线、中线 YC 与版本常量
    ├── geometry.py                  # 圆弧、圆角描边布尔合并、SVG 路径工具
    ├── tiles.py                     # 75 个无限连字切片
    ├── ttf_builder.py               # TrueType 轮廓转换与 OpenType GSUB 编译
    ├── proof.py                     # 可选校对图渲染
    ├── glyphs/                      # 95 个可打印 ASCII 字形
    │   ├── letters_upper.py         # A–Z
    │   ├── letters_lower.py         # a–z
    │   ├── digits.py                # 0–9
    │   └── symbols.py               # 标点与运算符
    └── ligatures/                   # 147 组静态连字
        ├── helpers.py               # 紧凑排列、波浪、井号导轨等公共函数
        ├── base.py                  # 核心基础连字
        ├── extras.py                # Fira Code v6 补全连字
        ├── extended.py              # 扩展语义 / 冒号 / 井号 / 波浪 / 括号连字
        └── overrides.py             # 加载动态覆盖保持 TTF 与 HTML 一致
```

## 字体度量（Metrics）

- **字体家族 / PostScript 名**：`Filide Font` / `FilideFont-Regular`
- **版本**：`Version 1.000`（`v1.0`，由 `VERSION` 文件统一管理）
- **逻辑网格**：单字符 `12 × 24`（`SCALE = 50.0`）
- **单位与行高**：`unitsPerEm = 1000`，`ascent = 820`，`descent = -230`，`lineGap = 150`
- **大写高 / 小写 x 高**：`sCapHeight = 700`，`sxHeight = 450`
- **基础线宽**：逻辑网格 `1.6`（对应 `80` 字体单位，端点半径 `0.8`），统一采用圆头端点与圆角连接（`round` cap & join）
- **孤立圆点**：直径为线宽的 **1.36×**（SVG 预览页中以实心圆渲染，TTF 中同步使用 `r × 1.36` 实心圆轮廓）

## 字形与连字设计亮点

- **纯正圆弧与克制笔画**：曲线与勾部均使用等半径圆弧；取消 `I` 的衬线，采用单层 `a` 与柔和弧勾的 `i`/`j`/`l`/`t`；`S`/`s`/`$` 采用上小下大的平衡双圆比例。
- **连续平滑波浪与解析交点**：
  - `~` 长链在遭遇 `|`、`/`、`\` 时整段正弦波连续贯穿至障碍符中心 `xc`（统一过零相位，无挤出的半格小弧线）；
  - `->~`、`~<-`、`~~~>-`、`-~~~>-` 按整段归一化进度施加平滑衰减包络（`env = 1 - u^2.8`）；
  - `_/`、`/_`、`_\` 等跨轨道混连通过解析交点函数 `xAtY(y)` 计算准确停靠点，避免横线突出斜杠。
- **147 个编程连字**（2 字符 79 个 / 3 字符 62 个 / 4 字符 6 个）：
  - **2 字符（79 个）**：`!!`、`!=`、`!~`、`#!`、`##`、`#(`、`#)`、`#:`、`#=`、`#?`、`#[`、`#_`、`#{`、`$>`、`%%`、`&&`、`(#`、`({`、`**`、`*/`、`*=`、`*>`、`++`、`+=`、`+>`、`--`、`-=`、`->`、`-|`、`.-`、`..`、`.=`、`/*`、`//`、`/=`、`/>`、`/\`、`::`、`:<`、`:=`、`:>`、`;;`、`<$`、`<*`、`<+`、`<-`、`</`、`<:`、`<<`、`<=`、`<>`、`<|`、`<~`、`==`、`=>`、`=~`、`>:`、`>=`、`>>`、`?.`、`??`、`[|`、`\/`、`\`、`]#`、`^=`、`__`、`{|`、`|-`、`|=`、`|>`、`|]`、`||`、`|}`、`})`、`~-`、`~>`、`~@`、`~~`
  - **3 字符（62 个）**：`!==`、`###`、`#_(`、`#{}`、`&&&`、`***`、`+++`、`---`、`-->`、`->>`、`-|>`、`...`、`..<`、`..=`、`///`、`:::`、`::<`、`::=`、`::>`、`:<:`、`<$>`、`<*>`、`<+>`、`<--`、`<->`、`</>`、`<::`、`<:<`、`<<-`、`<<<`、`<<=`、`<=<`、`<==`、`<=>`、`<|-`、`<|>`、`<||`、`<~>`、`=!=`、`=/=`、`=:=`、`=<<`、`=<=`、`==<`、`===`、`==>`、`=>=`、`=>>`、`>::`、`>:>`、`>==`、`>=>`、`>>=`、`>>>`、`___`、`_|_`、`www`、`||-`、`||=`、`||>`、`|||`、`~~>`
  - **4 字符（6 个）**：`####`、`<!--`、`<<==`、`<|||`、`==>>`、`|||>`
  - **特殊保留**：精确 3 个等号 `===` 保持三条平行横线，4 个及以上 `====` 才会切换为连续双横线长链；`~/` 与 `\~` 保留拆分以避免误连文件路径和转义符。
- **75 个无限链式切片**（`calt` 上下文替换）：支持任意长度的 `-`、`=`、`_`、`#`、`~` 连续横线与加长箭头（如 `----->`、`=====>`、`<-----`）。

## 本地构建与开发工作流

### 环境依赖

- **Python** 3.10+（推荐 3.11）
- **Node.js** 18+（用于从 HTML 动态引擎同步覆盖数据与展示图 token）

```bash
pip install -r requirements.txt
```

### 一键构建流程

```bash
# 1. 从 filide-font-specimen.html 同步动态连字覆盖到 data/dyn_lig_overrides.json
node scripts/sync_overrides.mjs

# 2. 编译 FilideFont-Regular.ttf 并导出 glyphs_data.json / ligatures_data.json
python3 scripts/build.py

# 3. 重新导出最新 token 并渲染三张 2× Retina 展示图（兼容 Windows / macOS / Linux）
python3 scripts/render_readme_images.py
```

## 预览页使用说明

直接用浏览器打开 `filide-font-specimen.html`（完全离线可用）：

- 在顶部文本框输入任意代码或符号，实时观察连字与无限延伸效果。
- 通过滑块自由调节 **字号**、**线宽**、**字距**、**颜色**，并支持一键开关 **连字** 与 **网格参考线**。
- 点击下方任意 **字符卡片** 可打开放大检查器查看基准线、中心线、路径数据，并支持复制或下载单字 SVG；点击 **连字卡片** 可直接复制该连字的 SVG 代码。

## 许可证

Filide Font 按 GNU General Public License v3.0（GPL-3.0-only）授权。许可证全文见 [LICENSE](LICENSE)。
