# Filide Font

![Filide Font Hero Banner](images/hero-banner.png)

**Filide Font** 是一款圆头等宽编程字体（Rounded-Stroke Monospace），参考 Fira Code 的编程连字与 Console UI 体系设计，提供 **Variable Font（可变字体）**、**8 个静态字重（TTF + WOFF2）**，并内置真实的 OpenType `GSUB`（VF `38` 项 / 静态 `37` 项特性：`calt`、`liga`、`rvrn`、`zero`、`ss01`–`ss04`、`cv01`–`cv10`、`cv30`–`cv49`）连字、手写斜体（Cursive Italic）、字母连字、无限链式延伸与 **2× 双倍宽度全角字符 / 中文标点**。

## 视觉预览

### 代码编辑器实景效果

![Filide Font Code Preview](images/code-preview.png)

### 无限链式延伸与创意连字设计

![Filide Font Ligatures Showcase](images/ligatures-showcase.png)

### 英文手写斜体与字母连字

![Filide Font Cursive Italic Showcase](images/cursive-showcase.png)

### 字符集与精调变体总览

![Filide Font Charset and Alternates Showcase](images/charset-showcase.png)

### CJK 2:1 等宽扩展版本（SC / TC / JP / KR）

![Filide Font CJK Showcase](images/cjk-showcase.png)

## 项目结构

```text
FilideFont/
├── VERSION                          # 统一版本源（3.2.0）
├── README.md                        # 说明文档
├── LICENSE                          # SIL Open Font License 1.1 (OFL-1.1) 许可证
├── requirements.txt                 # Python 依赖清单
├── .gitignore                       # Git 忽略规则
├── filide-font-specimen.html        # 单文件交互式预览页与动态连字引擎
├── .github/workflows/
│   └── release.yml                  # 推送 v* 标签时自动构建并发布 Release
├── images/                          # README 2× Retina 高清展示图（由编译后的 TTF 直接渲染）
│   ├── hero-banner.png
│   ├── ligatures-showcase.png
│   ├── cursive-showcase.png
│   ├── code-preview.png
│   ├── charset-showcase.png
│   └── cjk-showcase.png
├── scripts/
│   ├── sync_overrides.mjs           # （可选）仅在修改 HTML 动态引擎后手动回写到 src/
│   ├── export_showcase_tokens.mjs   # （可选）从 HTML 导出 token 数据
│   ├── build.py                     # 构建 VF、8 个静态字重（TTF/WOFF2）及 JSON 元数据
│   ├── verify.py                    # 自动化校验（版本、步宽、全角 2×、gvar、WOFF2、字符块与 HTML 同步）
│   ├── build_cjk.py                 # 构建 SC / TC / JP / KR 独立 2:1 CJK 版本（支持 --no-trim-stubs）
│   ├── rhr_trim.py                  # Resource Han Rounded 横/竖底部 U 形短脚齐平裁剪（JP / KR）
│   ├── render_readme_images.py      # 从 dist/ 编译好的 TTF 直接渲染 README 2× Retina 展示图
│   └── package.py                   # 分目录打包发布压缩包 FilideFont-package.zip
├── dist/                            # 本地构建输出（由 Git 忽略）
│   ├── FilideFont-VF.{ttf,woff2}    # 可变字体（wght 300..700, slnt -10..0）
│   ├── FilideFont-Regular.{ttf,woff2}
│   ├── FilideFont-Italic.{ttf,woff2}
│   ├── weights/
│   │   ├── ttf/                 # 8 个静态字重 TTF（Light..Bold + Italic）
│   │   └── woff2/               # 8 个静态字重 WOFF2（网页字体）
│   └── {sc,tc,jp,kr}/           # 独立 2:1 CJK 版本（FilideFont{SC,TC,JP,KR}-Regular.{ttf,woff2}）
└── src/filide_font/
    ├── constants.py                 # 网格、线宽、基线、中线 YC、is_fullwidth() 与版本常量
    ├── geometry.py                  # 圆弧、圆角描边布尔合并、FILL 多边形与 SVG 工具
    ├── tiles.py                     # 109 个基础无限连字切片
    ├── ttf_builder.py               # TrueType 轮廓转换与 OpenType GSUB 编译
    ├── vf_builder.py                # 可变字体（gvar / fvar / avar / FeatureVariations）构建
    ├── proof.py                     # 可选校对图渲染
    ├── glyphs/                      # 1010 个 Unicode 字符字形（894 半角 + 116 全角/中文标点）
    │   ├── letters_upper.py         # A–Z
    │   ├── letters_lower.py         # a–z
    │   ├── digits.py                # 0–9
    │   ├── symbols.py               # ASCII 标点与运算符
    │   ├── latin_ext.py             # Latin-1 扩展与常用排版符号
    │   ├── symbols_ext.py           # 数学符号、箭头、基础制表符、希腊字母
    │   ├── console_ui.py            # Powerline、键盘/技术符号、方块、进度条、八卦符号
    │   ├── programming_ext.py       # Braille (256)、阴影块、单双线制表符、上/下标、Powerline Extra、几何图形与补全希腊字母
    │   ├── v23_ext.py               # UI/圆角四花色、数学逻辑补充、分数标点与剩余 70 个制表符
    │   ├── italic_cursive.py        # 20 个斜体手写小写字母（abdfhijklmnpqrtuvwxy）
    │   ├── fullwidth.py             # 116 个 2× 双倍宽度全角 ASCII 与 CJK 标点（advance = 1200）
    │   └── alternates.py            # 11 个基础 OpenType 风格变体字形（zero / ss01–ss02 / cv01–cv10）
    └── ligatures/                   # 173 组静态连字 + 28 个字母链式切片
        ├── helpers.py               # 紧凑排列、波浪、井号导轨等公共函数
        ├── base.py                  # 核心基础连字
        ├── extras.py                # Fira Code v6 补全连字
        ├── extended.py              # 扩展语义 / 冒号 / 井号 / 波浪 / 括号连字
        ├── italic_cursive_ligs.py   # 20 组手写斜体连字 + 16 个 l 无限链切片 + 6 个 t/f 交错切片
        ├── upright_letter_ligs.py   # 6 组直立字母连字 + 6 个 t/f 交错切片
        ├── dyn_overrides.json       # 内置于 src/ 的 48 组动态连字覆盖数据（构建无需 Node.js）
        └── overrides.py             # 加载内置 dyn_overrides.json 保持字形一致
```

## 字体度量（Metrics）

- **字体家族 / PostScript 名**：`Filide Font` / `FilideFont-Regular`
- **版本**：`Version 3.200`（`VERSION`: `3.2.0`）
- **字形总数**：
  - **静态字重（Regular / Italic 等）**：`1352`（`1010` 个 Unicode 字符［`894` 半角 + `116` 全角］、`147` 个基础编程连字、`109` 个基础链式切片、`42` 个斜体手写连字与链切片、`12` 个直立字母连字与链切片、`11` 个基础风格变体、`20` 个 `.ss03` 斜体直版备选及 `.notdef`）
  - **可变字体（VF）**：`1372`（额外包含 `20` 个 `.cursive` 变体字形，`gvar` 覆盖率 **100% [1372/1372]**）
- **OpenType GSUB 特性**：VF `38` 项（含 `rvrn`）/ 静态 `37` 项（`calt`、`liga`、`zero`、`ss01`–`ss04`、`cv01`–`cv10`、`cv30`–`cv49`）
- **可变字体轴**：`wght`（`300..700`，默认 `400`）× `slnt`（`-10..0`，默认 `0`），内置 `8` 个命名实例
  - **`FeatureVariations` 默认启用手写斜体与连字**：当 `slnt` 处于 `-10..-5`（归一化 `-1.0..-0.5`）时，自动切换 `rvrn`（20 个手写小写字母）与 `liga`（手写连字及 `l`、`t`/`f` 无限链）
- **静态字重（TTF + WOFF2）**：`Light`、`Regular`、`Medium`、`SemiBold`、`Bold`、`LightItalic`、`Italic`、`BoldItalic`
- **逻辑网格**：半角单字符 `12 × 24`（`advance = 600`），全角双倍宽 `24 × 24`（`advance = 1200`，`2.00×`）
- **单位与行高**：`unitsPerEm = 1000`，`ascent = 820`，`descent = -230`，`lineGap = 150`
- **大写高 / 小写 x 高**：`sCapHeight = 700`，`sxHeight = 450`
- **基础线宽**：逻辑网格 `1.6`（对应 `80` 字体单位，端点半径 `0.8`），统一采用圆头端点与圆角连接（`round` cap & join）
- **孤立圆点**：直径为线宽的 **1.36×**（SVG 预览页中以实心圆渲染，TTF 中同步使用 `r × 1.36` 实心圆轮廓）

## 字符集覆盖（1010 个字符）

- **完整满格核心终端块**：
  - **Box Drawing（`U+2500`–`U+257F`）**：**128 / 128**（含单线、双线、圆角、粗线、虚线、单双混排与细粗混排）
  - **Block Elements（`U+2580`–`U+259F`）**：**32 / 32**（含 1/8–8/8 块与 `░ ▒ ▓` 阴影块）
  - **Braille Patterns（`U+2800`–`U+28FF`）**：**256 / 256**（标准 2×4 点阵，兼容 `btop` / `htop` / 终端图表）
- **全角 ASCII 与 CJK 标点（`116` 个，`advance = 1200`）**：
  - 全角空格 `U+3000`
  - 全角 ASCII `U+FF01`–`U+FF5E`（`94` 个）与货币/符号 `￠ ￡ ￣ ￥`（`U+FFE0/FFE1/FFE3/FFE5`）
  - `17` 个常用中文标点：`、 。 〈〉 《》 「」 『』 【】 〔〕 〖〗 ・`（其中 `【】` 采用实心饱满的东亚方头括号造型，且 `U+3000`–`U+303F` 在斜体下保持 `0°` 直立对齐）
- **Console UI 与 Powerline**：Powerline 分隔符（`      `）及 Extra 圆角/斜切（`     `）、键盘与技术符号（`⌘ ⌥ ⌃ ⌄ ⌤ ⎋ ⏏ ⌫ ⌦ ⌨ ⏎ ⇧` 等）、方块与状态框、带圈符号、进度条与 Spinner、八卦符号、几何图形与统一圆角四花色（`♠ ♣ ♥ ♦`）。
- **多语言与数学**：ASCII 95 字符、Latin-1 扩展（66）、常用大小写希腊字母（35）、上/下标（32）、常用分数与标点、数学/逻辑/集合运算符与补充箭头。

## 字形与连字设计亮点

- **纯正圆弧与克制笔画**：曲线与勾部均使用等半径圆弧或平滑三次贝塞尔曲线；取消 `I` 的衬线，采用单层 `a` 与柔和弧勾的 `i`/`j`/`l`/`t`；`S`/`s`/`$` 采用上小下大的平衡双圆比例。
- **手写斜体与字母连字（默认开启）**：
  - **`20` 个手写斜体小写字母**：`abdfhijklmnpqrtuvwxy`（在静态 Italic 与 VF `slnt -10..-5` 下默认生效）。
  - **`20` 组斜体手写连字**：`ff`、`fi`、`ffi`、`ft`、`tf`、`tt` 及 `14` 组保留主干轮廓的 `*l`（`Cl`、`cl`、`el`、`il`、`tl`、`ll`、`al`、`dl`、`hl`、`kl`、`ml`、`nl`、`ul`、`xl`）。
  - **`16` 个无限 `l` 链式切片**：`14` 个 `liga_it_*l_open` + `liga_it_l_mid` + `liga_it_l_end`，支持任意长度的 `allll`、`Callll`、`ellll`、`kllll` 无缝连接。
  - **`6` 个直立字母连字**：`ff`、`ft`、`tf`、`tt`、`fi`、`ffi`（`liga_up_*`），搭配 `6` 个直立及 `6` 个斜体 `t`/`f` 无限交错切片（`liga_{it,up}_{t,f}_tf_{start,mid,end}`），支持任意长度的 `ftftf`、`tftftf` 横梁齐平连写。
- **连续平滑波浪与解析交点**：
  - `~` 长链在遭遇 `|`、`/`、`\` 时整段正弦波连续贯穿至障碍符中心 `xc`（统一过零相位，无挤出的半格小弧线）；
  - `->~`、`~<-`、`~~~>-`、`-~~~>-` 按整段归一化进度施加平滑衰减包络（`env = 1 - u^2.8`）；
  - `_/`、`/_`、`_\` 等跨轨道混连通过解析交点函数 `xAtY(y)` 计算准确停靠点，避免横线突出斜杠。
- **147 个基础编程连字**（2 字符 79 个 / 3 字符 62 个 / 4 字符 6 个）：
  - **2 字符（79 个）**：`!!`、`!=`、`!~`、`#!`、`##`、`#(`、`#)`、`#:`、`#=`、`#?`、`#[`、`#_`、`#{`、`$>`、`%%`、`&&`、`(#`、`({`、`**`、`*/`、`*=`、`*>`、`++`、`+=`、`+>`、`--`、`-=`、`->`、`-|`、`.-`、`..`、`.=`、`/*`、`//`、`/=`、`/>`、`/\`、`::`、`:<`、`:=`、`:>`、`;;`、`<$`、`<*`、`<+`、`<-`、`</`、`<:`、`<<`、`<=`、`<>`、`<|`、`<~`、`==`、`=>`、`=~`、`>:`、`>=`、`>>`、`?.`、`??`、`[|`、`\/`、`\\`、`]#`、`^=`、`__`、`{|`、`|-`、`|=`、`|>`、`|]`、`||`、`|}`、`})`、`~-`、`~>`、`~@`、`~~`
  - **3 字符（62 个）**：`!==`、`###`、`#_(`、`#{}`、`&&&`、`***`、`+++`、`---`、`-->`、`->>`、`-|>`、`...`、`..<`、`..=`、`///`、`:::`、`::<`、`::=`、`::>`、`:<:`、`<$>`、`<*>`、`<+>`、`<--`、`<->`、`</>`、`<::`、`<:<`、`<<-`、`<<<`、`<<=`、`<=<`、`<==`、`<=>`、`<|-`、`<|>`、`<||`、`<~>`、`=!=`、`=/=`、`=:=`、`=<<`、`=<=`、`==<`、`===`、`==>`、`=>=`、`=>>`、`>::`、`>:>`、`>==`、`>=>`、`>>=`、`>>>`、`___`、`_|_`、`www`、`||-`、`||=`、`||>`、`|||`、`~~>`
  - **4 字符（6 个）**：`####`、`<!--`、`<<==`、`<|||`、`==>>`、`|||>`
  - **特殊保留**：精确 3 个等号 `===` 保持三条平行横线，4 个及以上 `====` 才会切换为连续双横线长链；`~/` 与 `\~` 保留拆分以避免误连文件路径和转义符。
- **斜体下终端与中文标点保持直立**：Box Drawing（`128`）、Block Elements（`32`）、Powerline/Extra 分隔符（`10`）、进度条片段（`6`）及 CJK 标点区（`U+3000`–`U+303F`）在静态 Italic 与可变字体 `slnt=-10` 下均保持 `0°` 直立，确保跨行拼接无缝对齐。

## OpenType 特性（`rvrn` / `zero` / `ssXX` / `cvXX`）

| 特性 | 作用范围 | 效果说明 | 字形名 / 备注 |
| :--- | :--- | :--- | :--- |
| `calt` | 编程符号 | 上下文连字与无限链式延伸 | `109` 个基础切片 |
| `liga` | 符号与字母 | 精确编程连字、手写斜体连字与直立字母连字（默认开启） | `147 + 26` 组连字 |
| `rvrn` | `VF` `slnt -10..-5` | 在可变字体斜体区间自动启用 20 个手写体小写字母（强制生效） | `*.cursive` |
| `zero` | `0` | 点状零（Dotted zero） | `uni0030.zero` |
| `ss01` | `0` | 空心零（无斜杠无圆点） | `uni0030.plain` |
| `ss02` | `a`、`g` | 双层 `a` 与双层 `g` | `uni0061.ss02`、`uni0067.ss02` |
| `ss03` | `20` 个斜体字母与 `t`/`f` 链 | 关闭手写体并回退至标准斜倾字形，同时将字母连字切换为直立风格 `liga_up_*` | `*.ss03`、`liga_up_*` |
| `ss04` | 全部字母连字 | 关闭所有斜体与直立字母连字（保留编程符号连字与手写字母外形） | 通用开关（Regular/Italic/VF） |
| `cv01` | `0` | 空心零（复用 `ss01`） | `uni0030.plain` |
| `cv02`–`cv03` | `a`、`g` | 双层 `a` / 双层 `g`（复用 `ss02`） | `uni0061.ss02`、`uni0067.ss02` |
| `cv04` | `1` | 无底座极简 `1` | `uni0031.cv04` |
| `cv05` | `i` | 带衬线 `i` | `uni0069.cv05` |
| `cv06` | `l` | 无底勾直竖 `l` | `uni006C.cv06` |
| `cv07` | `4` | 开口 `4` | `uni0034.cv07` |
| `cv08` | `7` | 横杠 `7` | `uni0037.cv08` |
| `cv09` | `3` | 平顶 `3` | `uni0033.cv09` |
| `cv10` | `*` | 居中数学星号（`y = 11.0`） | `uni002A.cv10` |
| `cv30`–`cv49` | `abdfhijklmnpqrtuvwxy` | 逐字单独关闭对应斜体手写字母，回退为 `.ss03` 直版斜倾外形 | `cv30=a … cv49=y` |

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
/* 若想关闭全部字母连字（保留编程符号连字）: */
.no-letter-ligs {
  font-feature-settings: "ss04" 1;
}
/* 若想在斜体下关闭手写字母并回退至标准斜倾: */
em.oblique {
  font-feature-settings: "ss03" 1;
}
```

## CJK 扩展版本（SC / TC / JP / KR）

在保持轻量级拉丁/符号版（`scripts/build.py`）独立的前提下，可通过 `scripts/build_cjk.py` 按地区构建 **1200 / 600（2:1）** 等宽 CJK 版本，全部保留 Filide 既有 `1010` 个字符与 `37` 项 OpenType `GSUB` 特性：

| 版本 | 上游圆体来源（字重 ~350） | 默认字符集 | 字形总数 | TTF / WOFF2 | 备注 |
| :--- | :--- | :--- | ---: | :--- | :--- |
| **SC** | WenYuan Rounded SC（`wght=350`） | GB2312 | `8,115` | `3.53 MB` / `1.32 MB` | 简体中文 |
| **TC** | Chiron GoRound TC（`350N`） | Big5 | `14,403` | `7.06 MB` / `2.77 MB` | 繁体中文 |
| **JP** | Resource Han Rounded JP（`Normal`） | 假名 + Shift_JIS | `7,887` | `3.18 MB` / `1.12 MB` | 默认启用横/竖底脚裁剪（修正 `1,943` 字） |
| **KR** | Resource Han Rounded KR（`Normal`） | 谚文 + Jamo + KS X 1001 | `17,238` | `5.50 MB` / `1.42 MB` | 默认启用横/竖底脚裁剪（修正 `2,880` 字） |

- **横/竖底部出头齐平（`scripts/rhr_trim.py`）**：针对 JP / KR 默认将 `口、日、目、国、田、西、白、回、四、甲、申、由、高、明、時` 等矩形框与中竖贯穿字的底部 U 形短脚收齐成平滑圆角，并同步更新 `hmtx` 左边界 `lsb`；`門 / 巾 / 内 / 円 / 月 / 冊 / 用` 与 `厶 / 私 / 公 / 去 / 会 / 云` 等斜笔字形保持原样。

```bash
# 构建指定地区或全部 CJK 版本（需预先准备好对应源字体）
python3 scripts/build_cjk.py --variant jp
python3 scripts/build_cjk.py --variant kr
python3 scripts/build_cjk.py --variant all

# 如需保留 Resource Han Rounded 原始底脚出头
python3 scripts/build_cjk.py --variant jp --no-trim-stubs
```

## 本地构建、校验与打包

### 环境依赖

- **Python** 3.10+（推荐 3.11）
- **Node.js** 18+（仅在手动修改 HTML 动态引擎并运行 `sync_overrides.mjs` 时需要）

```bash
pip install -r requirements.txt
```

### 常用命令

```bash
# 1. 直接构建可变字体、8 个静态字重（TTF + WOFF2）并导出 JSON 元数据到 dist/（无需 Node.js）
python3 scripts/build.py

# 2. 自动化校验（版本元数据、半角 600 / 全角 1200 步宽、gvar 覆盖率、WOFF2 文件头、字符块完整性、HTML 同步）
python3 scripts/verify.py

# 3. 分目录打包到 dist/FilideFont-package.zip
#    内部结构: fonts/variable/、fonts/static/{ttf,woff2}/、source/
python3 scripts/package.py

# 4. 直接从 dist/ 编译好的 TTF 重新渲染五张 2× Retina 高清展示图
python3 scripts/render_readme_images.py
```

## 预览页使用说明

直接用浏览器打开 `filide-font-specimen.html`（完全离线可用）：

- 在顶部文本框输入任意代码、手写斜体词组或全角中文标点，实时观察连字、无限延伸与 **2× 全角布局网格**。
- 通过滑块自由调节 **字号**、**线宽**、**字距**、**颜色**，并支持一键开关 **连字**、**斜体** 与 **网格参考线**。
- 内置 **OpenType 特性** 交互开关栏（`zero`、`ss01`–`ss04`、`cv01`–`cv10`、`cv30`–`cv49`），实时渲染真实变体字形轮廓，并支持 **重置** 与一键 **复制 CSS**（`font-feature-settings`）。
- 支持按 **全角 / Console UI / 制表符 / 扩展符号 / 希腊 / 上下标 / Braille** 等分类快速筛选；点击任意字符或连字卡片可打开放大检查器（全角字符自动以 `2×` viewBox 渲染），并支持复制或下载单字 SVG。

## 许可证

Filide Font 按 SIL Open Font License, Version 1.1（OFL-1.1）授权，保留字体名称为 "Filide Font"。许可证全文见 [LICENSE](LICENSE)。
