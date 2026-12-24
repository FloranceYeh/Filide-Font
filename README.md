# Filide Font

![Filide Font Hero Banner](images/hero-banner.png)

**Filide Font** 是一款圆头等宽编程字体（Rounded-Stroke Monospace），主打**富有创意的连字字形设计**与支持任意长度延伸、多符号混连的 **`_` / `-` / `=` / `~` 无限链式连字**，搭配 `147` 组编程连字、**手写斜体（Cursive Italic）** 与字母连字，以及完整的 Console UI / 制表符 / 盲文点阵覆盖。项目同时提供 **Variable Font（可变字体）**、**10 档静态字重（5 直立 + 5 斜体，TTF + WOFF2）** 和 **2:1 等宽 CJK 扩展版本（SC / TC / JP / KR 轻量版与全集版）**，内置真实的 OpenType `GSUB` 特性（VF `38` 项 / 静态 `37` 项）。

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

### Nerd Font 图标扩展版本（NF / NFM）

![Filide Font Nerd Font Showcase](images/nf-showcase.png)

## 项目结构

```text
FilideFont/
├── Dockerfile                       # 免配环境 Docker 构建镜像（默认启动交互式向导）
├── .dockerignore                    # Docker 构建忽略规则
├── VERSION                          # 统一版本源（3.6.0）
├── README.md                        # 说明文档
├── CHANGELOG.md                     # 字体更新记录（Release 自动提取）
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
│   ├── cjk-showcase.png
│   └── nf-showcase.png
├── scripts/
│   ├── build_interactive.py         # 交互式一问一答构建向导（推荐入口，零依赖，支持 --dry-run）
│   ├── build.py                     # 统一构建入口（支持 --all/--nf/--nfm/--region/--cjk/--weights/--vf/--skip-base/--no-woff2）
│   ├── verify.py                    # 自动化校验（版本、步宽、2×、gvar、WOFF2、HTML 同步与 28 组 uharfbuzz 连字回归）
│   ├── package_release.py           # 生成 Release 17 个 ZIP（6 VF + 11 静态，均含 LICENSE）及 .sha256 校验文件
│   ├── render_readme_images.py      # 从 dist/ 编译好的 TTF 直接渲染 README 2× Retina 展示图
│   ├── builders/                    # 扩展字体子构建器
│   │   ├── build_cjk.py             # 构建 SC / TC / JP / KR 轻量版与全集版（支持 10 档静态字重［5 直立 + 5 斜体］、SC/TC VF 合并与底包缓存）
│   │   ├── build_nf.py              # 构建 Nerd Font 扩展版（NF 1200/900 与 NFM 600/600，支持静/动态 VF 基础字体）
│   │   ├── build_text.py            # （可选 / 不进 Release）构建比例宽度实验版 Filide Font Text（剔除连体并重算字宽）
│   │   └── rhr_trim.py              # Resource Han Rounded 横/竖底部 U 形短脚齐平裁剪（JP / KR）
│   └── tools/                       # 预览页与开发辅助工具
│       ├── sync_specimen.py         # 自动同步 filide-font-specimen.html（build.py 结尾自动调用）
│       ├── sync_overrides.mjs       # （可选）仅在修改 HTML 动态引擎后手动回写到 src/
│       └── export_showcase_tokens.mjs # （可选）从 HTML 导出 token 数据
├── sources/                         # 上游 CJK / NF 源字体缓存（由 Git 忽略）
├── dist/                            # 本地构建输出（由 Git 忽略）
│   ├── FilideFont-VF.{ttf,woff2}    # 可变字体（wght 300..700, slnt -10..0）
│   ├── FilideFont-Regular.{ttf,woff2}
│   ├── FilideFont-Italic.{ttf,woff2}
│   ├── weights/
│   │   ├── ttf/                     # 10 档静态字重 TTF（5 直立 + 5 斜体）
│   │   └── woff2/                   # 10 档静态字重 WOFF2（网页字体）
│   ├── {sc,tc,jp,kr}/               # 轻量地区版（FilideFont{SC,TC,JP,KR}-Regular.{ttf,woff2}）
│   ├── cjk-{sc,tc,jp,kr}/           # CJK 全集版（FilideFontCJK{SC,TC,JP,KR}-Regular.{ttf,woff2}）
│   ├── {nf,nfm}/                    # Nerd Font 版（FilideFont{NF,NFM}-*.{ttf,woff2}）
│   ├── nf-{sc,tc,jp,kr}/            # Nerd Font + 地区 CJK 组合版
│   ├── text/                        # （可选）比例宽度实验版 FilideFontText-*.{ttf,woff2}
│   └── release/                     # Release 打包输出（17 个 ZIP + .sha256）
└── src/filide_font/
    ├── constants.py                 # 网格、线宽、基线、中线 YC、is_fullwidth() 与版本常量
    ├── geometry.py                  # 圆弧、圆角描边布尔合并、FILL 多边形与 SVG 工具
    ├── tiles.py                     # 109 个基础无限连字切片
    ├── ttf_builder.py               # TrueType 轮廓转换与 OpenType GSUB 编译
    ├── vf_builder.py                # 可变字体（gvar / fvar / avar / FeatureVariations）构建
    ├── proof.py                     # 可选校对图渲染
    ├── glyphs/                      # 1287 个 Unicode 字符字形（1171 半角 + 116 全角/中文标点）
    │   ├── letters_upper.py         # A–Z
    │   ├── letters_lower.py         # a–z
    │   ├── digits.py                # 0–9
    │   ├── symbols.py               # ASCII 标点与运算符
    │   ├── latin_ext.py             # Latin-1 与 Latin Extended-A（128/128）扩展字母
    │   ├── symbols_ext.py           # 数学/FP、黑板粗体、箭头、制表符、希腊字母（含 35 个补全字符）
    │   ├── console_ui.py            # Powerline、键盘/技术符号、方块、进度条、八卦符号
    │   ├── programming_ext.py       # Braille (256)、阴影块、单双线制表符、上/下标、Powerline Extra、几何图形与补全希腊字母
    │   ├── v23_ext.py               # UI/圆角四花色、数学逻辑补充、分数标点与剩余 70 个制表符
    │   ├── italic_cursive.py        # 20 个斜体手写小写字母（abdfhijklmnpqrtuvwxy）
    │   ├── fullwidth.py             # 116 个 2× 双倍宽度全角 ASCII 与 CJK 标点（advance = 1200）
    │   ├── cyrillic.py              # 76 个西里尔字母（俄语 66 + 乌克兰/白俄罗斯扩展 10）
    │   └── alternates.py            # 12 个基础 OpenType 风格变体字形（zero / cv01–cv11）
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
- **版本**：`Version 3.600`（`VERSION`: `3.6.0`）
- **字形总数**：
  - **静态字重（Regular / Italic 等）**：`1630`（`1287` 个 Unicode 字符［`1171` 半角 + `116` 全角］、`147` 个基础编程连字、`109` 个基础链式切片、`42` 个斜体手写连字与链切片、`12` 个直立字母连字与链切片、`12` 个基础风格变体、`20` 个 `.ss03` 斜体直版备选及 `.notdef`）
  - **可变字体（VF）**：`1650`（额外包含 `20` 个 `.cursive` 变体字形，`gvar` 覆盖率 **100% [1650/1650]**）
- **OpenType GSUB 特性**：VF `38` 项（含 `rvrn`）/ 静态 `37` 项（`calt`、`liga`、`zero`、`ss03`–`ss05`、`cv01`–`cv11`、`cv30`–`cv49`）
- **可变字体轴**：`wght`（`300..700`，默认 `400`）× `slnt`（`-10..0`，默认 `0`），内置 `8` 个命名实例
  - **`FeatureVariations` 默认启用手写斜体与连字**：当 `slnt` 处于 `-10..-5`（归一化 `-1.0..-0.5`）时，自动切换 `rvrn`（20 个手写小写字母）与 `liga`（手写连字及 `l`、`t`/`f` 无限链）
- **静态字重（10 档，TTF + WOFF2）**：`Light`、`Regular`、`Medium`、`SemiBold`、`Bold`、`LightItalic`、`Italic`、`MediumItalic`、`SemiBoldItalic`、`BoldItalic`
- **逻辑网格**：半角单字符 `12 × 24`（`advance = 600`），全角双倍宽 `24 × 24`（`advance = 1200`，`2.00×`）
- **单位与行高**：`unitsPerEm = 1000`，`ascent = 820`，`descent = -230`，`lineGap = 150`
- **大写高 / 小写 x 高**：`sCapHeight = 700`，`sxHeight = 450`
- **基础线宽**：逻辑网格 `1.6`（对应 `80` 字体单位，端点半径 `0.8`），统一采用圆头端点与圆角连接（`round` cap & join）
- **孤立圆点**：直径为线宽的 **1.36×**（SVG 预览页中以实心圆渲染，TTF 中同步使用 `r × 1.36` 实心圆轮廓）

## 字符集覆盖（1287 个字符）

- **完整满格核心终端块**：
  - **Box Drawing（`U+2500`–`U+257F`）**：**128 / 128**（含单线、双线、圆角、粗线、虚线、单双混排与细粗混排）
  - **Block Elements（`U+2580`–`U+259F`）**：**32 / 32**（含 1/8–8/8 块与 `░ ▒ ▓` 阴影块）
  - **Braille Patterns（`U+2800`–`U+28FF`）**：**256 / 256**（标准 2×4 点阵，兼容 `btop` / `htop` / 终端图表）
- **全角 ASCII 与 CJK 标点（`116` 个，`advance = 1200`）**：
  - 全角空格 `U+3000`
  - 全角 ASCII `U+FF01`–`U+FF5E`（`94` 个）与货币/符号 `￠ ￡ ￣ ￥`（`U+FFE0/FFE1/FFE3/FFE5`）
  - `17` 个常用中文标点：`、 。 〈〉 《》 「」 『』 【】 〔〕 〖〗 ・`（其中 `【】` 采用实心饱满的东亚方头括号造型，且 `U+3000`–`U+303F` 在斜体下保持 `0°` 直立对齐）
- **Console UI 与 Powerline**：Powerline 分隔符（`      `）及 Extra 圆角/斜切（`     `）、键盘与技术符号（`⌘ ⌥ ⌃ ⌄ ⌤ ⎋ ⏏ ⌫ ⌦ ⌨ ⏎ ⇧` 等）、方块与状态框、带圈符号、进度条与 Spinner、八卦符号、几何图形与统一圆角四花色（`♠ ♣ ♥ ♦`）。
- **多语言与数学**：ASCII 95 字符、Latin-1 扩展、Latin Extended-A（`128/128`）、完整大小写希腊字母（`49/49`）、西里尔字母 Cyrillic（`76`：俄语 `66` + 乌克兰/白俄罗斯扩展 `10`）、黑板粗体（`7/7`：`ℕℤℚℝℂℙℍ`）、上/下标（`29`）、货币/排版标点、逻辑/集合/微积分运算符与补充箭头（含 `∄ ∌ ⊄ ⊅ ⊔ ⊓ ≺ ≻ ∬ ∮ ∓ ⟶ ⟹ ⟺`）。

## 字形与连字设计亮点

- **核心设计：符号无限连字（`_` / `-` / `=` / `~` 链，`109` 个 `calt` 模块化切片）**：基于单格 `12w`（`advance = 600`）切片与 OpenType `calt` 上下文替换，支持任意长度的连续延伸与多符号混连：
  - **`_` 链（基线单轨 `y = 19.6`）**：任意长度的 `_____` 无缝连接，并支持与 `|`、`/`、`\` 自由混连（如 `_|_`、`_/_`、`__\__`），横线通过交点计算精准停靠在竖/斜笔画处。
  - **`-` 链（中线单轨 `YC`）**：任意长度的 `-----` 无缝连接，支持与 `<`、`>`、`|`、`+`、`/`、`\`、`~` 组合（如 `----->`、`<----->`、`--|-->`、`--~--`），并通过平滑过渡切片（`tilde_h_to_wave` / `tilde_h_from_wave`）实现直轨与波浪的零斜率衔接。
  - **`=` 链（双平行轨 `YC ± 2.2`）**：`4` 个及以上 `====` 切换为任意长度的连续双横线长链（精确 `3` 字符 `===` 保留三条平行横线），支持与 `<`、`>`、`|`、`+`、`/`、`\`、`:`、`!`、`#` 组合，并提供双轨喇叭口展开端点（如 `==>`、`<<==`、`===<<==`、`==>>===`）。
  - **`~` 链（连续正弦波 `amp = 2.0`）**：任意长度的 `~~~~~` 以单格整周期零相位无缝衔接，支持与 `<`、`>`、`|`、`+`、`/`、`\` 组合及 `~@` / `@~` 的 `0.75` 周期切线连接；交接处采用余弦/正弦 C¹ 缓入缓出（窄跨度自动缩放振幅），消除尖折与挤出的半格小弧线。
  - **辅助 `#` 链**：`#####` 等任意长度连续延伸，每格保留双横轨与一条斜杠。

- **纯正圆弧与克制笔画**：曲线与勾部均使用等半径圆弧或平滑三次贝塞尔曲线；取消 `I` 的衬线，采用单层 `a` 与柔和弧勾的 `i`/`j`/`l`/`t`；`S`/`s`/`$` 采用上小下大的平衡双圆比例。
- **手写斜体与字母连字（默认开启）**：
  - **`20` 个手写斜体小写字母**：`abdfhijklmnpqrtuvwxy`（在静态 Italic 与 VF `slnt -10..-5` 下默认生效）。
  - **`20` 组斜体手写连字**：`ff`、`fi`、`ffi`、`ft`、`tf`、`tt` 及 `14` 组保留主干轮廓的 `*l`（`Cl`、`cl`、`el`、`il`、`tl`、`ll`、`al`、`dl`、`hl`、`kl`、`ml`、`nl`、`ul`、`xl`）。
  - **`16` 个无限 `l` 链式切片**：`14` 个 `liga_it_*l_open` + `liga_it_l_mid` + `liga_it_l_end`，支持任意长度的 `allll`、`Cllll`、`ellll`、`kllll` 无缝连接。
  - **`6` 个直立字母连字**：`ff`、`ft`、`tf`、`tt`、`fi`、`ffi`（`liga_up_*`），搭配 `6` 个直立及 `6` 个斜体 `t`/`f` 无限交错切片（`liga_{it,up}_{t,f}_tf_{start,mid,end}`），支持任意长度的 `ftftf`、`tftftf` 横梁齐平连写。
- **连续平滑波浪与解析交点**：
  - `~` 长链在遭遇 `|`、`/`、`\` 时整段正弦波连续贯穿至障碍符中心 `xc`（统一过零相位，无挤出的半格小弧线）；
  - `->~`、`~<-`、`~~~>-`、`-~~~>-` 按整段归一化进度施加平滑衰减包络（`env = 1 - u^2.8`）；
  - `_/`、`/_`、`_\` 等跨轨道混连通过解析交点函数 `xAtY(y)` 计算准确停靠点，避免横线突出斜杠。
- **147 个基础编程连字**（2 字符 79 个 / 3 字符 62 个 / 4 字符 6 个）：
  - **2 字符（79 个）**：`!!`、`!=`、`!~`、`#!`、`##`、`#(`、`#)`、`#:`、`#=`、`#?`、`#[`、`#_`、`#{`、`$>`、`%%`、`&&`、`(#`、`({`、`**`、`*/`、`*=`、`*>`、`++`、`+=`、`+>`、`--`、`-=`、`->`、`-|`、`.-`、`..`、`.=`、`/*`、`//`、`/>`、`/=`、`/\`、`::`、`:<`、`:=`、`:>`、`;;`、`<$`、`<*`、`<+`、`<-`、`</`、`<:`、`<<`、`<=`、`<>`、`<|`、`<~`、`==`、`=>`、`=~`、`>:`、`>=`、`>>`、`?.`、`??`、`[|`、`\/`、`\\`、`]#`、`^=`、`__`、`{|`、`|-`、`|=`、`|>`、`|]`、`||`、`|}`、`})`、`~-`、`~>`、`~@`、`~~`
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
| `ss03` | `20` 个斜体字母与 `t`/`f` 链 | 关闭手写体并回退至标准斜倾字形，同时将字母连字切换为直立风格 `liga_up_*` | `*.ss03`、`liga_up_*` |
| `ss04` | 全部字母连字 | 关闭所有斜体与直立字母连字（保留编程符号连字与手写字母外形） | 通用开关（Regular/Italic/VF） |
| `ss05` | `fi`、`ffi` | 仅关闭 `fi` / `ffi` 连字并拆回独立 `f` + `i`（保留其他字母与编程连字） | 通用开关（Regular/Italic/VF） |
| `cv01` | `0` | 空心零（无斜杠无圆点） | `uni0030.plain` |
| `cv04` | `1` | 无底座极简 `1` | `uni0031.cv04` |
| `cv09` | `3` | 平顶 `3` | `uni0033.cv09` |
| `cv07` | `4` | 开口 `4` | `uni0034.cv07` |
| `cv08` | `7` | 横杠 `7` | `uni0037.cv08` |
| `cv02` | `a` | 双层 `a` | `uni0061.ss02` |
| `cv03` | `g` | 双层 `g` | `uni0067.ss02` |
| `cv05` | `i` | 带衬线小写 `i` | `uni0069.cv05` |
| `cv06` | `l` | 无底勾直竖 `l` | `uni006C.cv06` |
| `cv11` | `I` | 带上下横线衬线大写 `I`（与 `cv05` 独立） | `uni0049.cv11` |
| `cv10` | `*` | 居中数学星号（`y = 11.0`） | `uni002A.cv10` |
| `cv30`–`cv49` | `abdfhijklmnpqrtuvwxy` | 逐字单独关闭对应斜体手写字母，回退为 `.ss03` 直版斜倾外形 | `cv30=a … cv49=y` |

在 CSS 中启用示例：

```css
code {
  font-family: "Filide Font", monospace;
  font-feature-settings: "zero" 1, "cv05" 1, "cv06" 1, "cv08" 1, "cv10" 1;
}
/* 仅关闭 fi / ffi 连字（保留其他字母与编程连字）: */
.no-fi-lig {
  font-feature-settings: "ss05" 1;
}
/* 关闭全部字母连字（保留编程符号连字）: */
.no-letter-ligs {
  font-feature-settings: "ss04" 1;
}
/* 斜体下关闭手写字母并回退至标准斜倾: */
em.oblique {
  font-feature-settings: "ss03" 1;
}
```

### 常见编辑器 / 终端配置

<details>
<summary><b>VS Code</b></summary>

```json
{
  "editor.fontFamily": "'Filide Font', monospace",
  "editor.fontLigatures": "'calt', 'liga', 'zero', 'ss05', 'cv05', 'cv06', 'cv08', 'cv10'"
}
```
如需关闭全部字母连字改为 `'ss04'`；如需斜体回退直版斜倾加上 `'ss03'`。

</details>

<details>
<summary><b>JetBrains IDE（IntelliJ / PyCharm / GoLand 等）</b></summary>

打开 `Settings → Editor → Font`：
- Font 选择 `Filide Font`（或 `Filide Font NF SC`）
- 勾选 **Enable ligatures**
- 可在 **Typography Settings** 中按需切换字重与行高

</details>

<details>
<summary><b>Ghostty</b></summary>

```ini
font-family = Filide Font NF SC
font-size = 14
font-feature = +zero
font-feature = +ss05
font-feature = +cv05
font-feature = +cv06
font-feature = +cv08
font-feature = +cv10
```

</details>

<details>
<summary><b>WezTerm</b></summary>

```lua
local wezterm = require("wezterm")
return {
  font = wezterm.font("Filide Font NF SC", { weight = "Regular" }),
  font_size = 14.0,
  harfbuzz_features = { "calt=1", "liga=1", "zero=1", "ss05=1", "cv05=1", "cv06=1", "cv08=1", "cv10=1" },
}
```

</details>

<details>
<summary><b>Kitty</b></summary>

```conf
font_family      Filide Font NF SC
font_size        14.0
font_features    FilideFont-Regular +zero +ss05 +cv05 +cv06 +cv08 +cv10
font_features    FilideFont-Italic  +zero +ss05 +cv05 +cv06 +cv08 +cv10
```

</details>

<details>
<summary><b>Alacritty</b></summary>

```toml
[font]
size = 14.0

[font.normal]
family = "Filide Font NF SC"
style = "Regular"

[font.italic]
family = "Filide Font NF SC"
style = "Italic"
```
> Alacritty 默认不启用编程连字与 OpenType 变体；如需连字与 `ss05`/`cv*` 开关，建议使用 Ghostty、WezTerm 或 Kitty。

</details>

## CJK 扩展版本（SC / TC / JP / KR）

在保持轻量级拉丁/符号版（`scripts/build.py`）独立的前提下，可通过 `scripts/builders/build_cjk.py` 按地区构建 **1200 / 600（2:1）** 等宽 CJK 版本，全部保留 Filide 既有 `1287` 个字符与 `37` 项 OpenType `GSUB` 特性。

### 轻量地区版（`--variant all`）

| 字体名称 | 字符集 | 字形总数 | TTF / WOFF2 | 备注 |
| :--- | :--- | ---: | :--- | :--- |
| **Filide Font SC** | GB2312（一/二级汉字） | `8,115` | `3.53 MB` / `1.32 MB` | 简体中文 |
| **Filide Font TC** | Big5（一/二级汉字） | `14,403` | `7.06 MB` / `2.77 MB` | 繁体中文 |
| **Filide Font JP** | 平/片假名 + Shift_JIS（一/二级汉字） | `7,887` | `3.18 MB` / `1.12 MB` | 日文（裁剪短脚 `1,943` 字） |
| **Filide Font KR** | 谚文 + 兼容 Jamo + KS X 1001 汉字 | `17,238` | `5.50 MB` / `1.42 MB` | 韩文（裁剪短脚 `2,880` 字） |

### CJK 全集版（`--variant all-full`）

全集版提取上游字体在 **CJK 统一表意文字基本区**（`U+4E00`–`U+9FFF`）、**平/片假名**（`U+3041`–`U+3096`、`U+30A1`–`U+30FE`）、**谚文兼容字母**（`U+3131`–`U+318E`）与**谚文音节**（`U+AC00`–`U+D7A3`）内的全部可用字形：

| 字体名称 | 区域字形标准 | 字形总数 | TTF / WOFF2 | 备注 |
| :--- | :--- | ---: | :--- | :--- |
| **Filide Font CJK SC** | 简体中文标准 | `22,523` | `12.05 MB` / `4.19 MB` | 全集汉字 + 假名（不含谚文） |
| **Filide Font CJK TC** | 繁体中文标准 | `33,789` | `14.82 MB` / `5.09 MB` | 全集汉字 + 假名 + 谚文 |
| **Filide Font CJK JP** | 日文标准 | `14,371` | `6.30 MB` / `2.17 MB` | 全集可用汉字 + 假名（裁剪短脚 `3,982` 字） |
| **Filide Font CJK KR** | 韩文标准 | `20,936` | `7.23 MB` / `2.02 MB` | 全集可用汉字 + 谚文（裁剪短脚 `3,971` 字） |

### CJK 字符集与上游字体来源

- **SC / CJK SC**：源自 [WenYuanFonts](https://github.com/takushun-wu/WenYuanFonts) 的 `WenYuan Rounded SC`（可变字体 `WenYuanRoundedSCVF.ttf`，线性映射 `wght 280 / 350 / 450 / 550 / 650` 对齐 Filide 5 档直立字重及 VF；斜体复用对应直立 CJK 源，拉丁倾斜、汉字直立）。
- **TC / CJK TC**：源自 [chiron-go-round-tc](https://github.com/chiron-fonts/chiron-go-round-tc) 的 `Chiron GoRound TC`（可变字体 `ChironGoRoundTCVF.ttf`，支持 10 档静态字重［5 直立 + 5 斜体］及 VF；无 VF 时可回退 `ChironGoRoundTC-350N.ttf`）。
- **JP / CJK JP**：源自 [Resource-Han-Rounded](https://github.com/CyanoHao/Resource-Han-Rounded) 的 `Resource Han Rounded JP`（`v0.990` 静态 5 档：`Light / Normal / Regular / Medium / Bold`，无原生 VF）。
- **KR / CJK KR**：源自 [Resource-Han-Rounded](https://github.com/CyanoHao/Resource-Han-Rounded) 的 `Resource Han Rounded KR`（`v0.990` 静态 5 档：`Light / Normal / Regular / Medium / Bold`，无原生 VF）。
- **横/竖底部出头齐平（`scripts/builders/rhr_trim.py`）**：针对 JP / KR 默认将 `口、日、目、国、田、西、白、回、四、甲、申、由、高、明、時` 等矩形框与中竖贯穿字的底部 U 形短脚收齐成平滑圆角，并同步更新 `hmtx` 左边界 `lsb`。

> 源字体拉取与构建命令统一整理在下方 [本地构建、校验与打包](#本地构建校验与打包)。

## Nerd Font 版本（NF / NFM）

基于 `fontTools` 从官方 [ryanoasis/nerd-fonts](https://github.com/ryanoasis/nerd-fonts)（`v3.5.1`）的 `SymbolsNerdFontMono-Regular.ttf` 合并 **`+10,594` 个开发者图标**，自动跳过与 Filide 重合的 `30` 个码位，完整保留全部 `1287` 个基础字符与 `37` 项 OpenType `GSUB` 特性。

| 字体名称 | 步宽 / 图标尺寸 | 适用场景 | 字形总数 | TTF / WOFF2 |
| :--- | :--- | :--- | ---: | :--- |
| **Filide Font NF** | `1200` / `900`（2:1 双格，左右各留 `150`） | **默认推荐**：IDE / GUI 及图标后带空格的终端（`eza`、`starship`、`nvim` 等） | `11,946` | `2.52 MB` / `1.07 MB` |
| **Filide Font NFM** | `600` / `600`（1:1 单格，零溢出） | 严格 `wcwidth=1` 终端、无空格紧凑状态栏（`tmux`、`waybar` 等） | `11,946` | `2.48 MB` / `1.00 MB` |

> 符号包拉取与构建命令统一整理在下方 [本地构建、校验与打包](#本地构建校验与打包)。

## 比例宽度实验版（Filide Font Text，仅本地自建）

`Filide Font Text` 是与正式等宽主线**完全隔离**的比例宽度（Proportional Sans）实验脚本，**不会**进入 `.github/workflows/release.yml` 或 GitHub Release 发布包。若你想在笔记、文档或界面场景下使用同一套圆头风格，可以主动在本地运行 `scripts/builders/build_text.py` 构建：

- **剔除全部编程连体**：移除 `GSUB`、`GPOS`、`GDEF` 表，所有符号与字母按原字符独立渲染。
- **按真实墨水边界重算字宽**：根据每个字形的 `[xMin, xMax]` 与光学留白动态计算 `advanceWidth`（`Regular` 实测 `644` 个比例字形，平均步宽 `526` vs Mono `600`）。
- **保留必须对齐的区块**：全角 CJK、制表符（`U+2500–U+257F`）、块元素（`U+2580–U+259F`）与盲文（`U+2800–U+28FF`）保持原有固定宽度。
- **独立元信息**：家族名改为 **`Filide Font Text`**（PS 名 `FilideFontText-<weight>`），可与正式等宽 `Filide Font` 并存安装；设置 `OS/2.panose = (2, 3)`、`post.isFixedPitch = 0`，并保留 `gasp` v1 `{0xFFFF: 0x000F}`。

```shell
# 先构建基础版，再生成比例宽度 Regular + WOFF2（输出到 dist/text/）
python3 scripts/build.py
python3 scripts/builders/build_text.py --weights Regular --woff2

# 构建全部 10 档静态字重（5 直立 + 5 斜体）
python3 scripts/builders/build_text.py --weights all --woff2
```

| 参数 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `--weights` | `Regular` | 逗号分隔字重名，或 `all`（全部 10 档） |
| `--padding` | `52` | 常规字符左右光学留白（字体单位） |
| `--punct-padding` | `44` | 窄标点 `.,:;!'\|` 左右留白（字体单位） |
| `--space-width` | `280` | 空格步宽（字体单位） |
| `--woff2` | 关闭 | 同步导出网页端 `.woff2` 文件 |

## Release 下载指南（按「做减法」选）

GitHub Release 共发布 **17 个 ZIP**（**6 个独立 VF 包 + 11 个静态多字重包**，每个压缩包均内置 `LICENSE` 并附带 `.sha256` 校验文件）：

1. **全都要（推荐首选）**：下 `FilideFontNF-SC-VF.zip` 或 `FilideFontNF-TC-VF.zip`（写代码 + 2:1 中文字形 + Nerd Font 图标 + 连续字重调节）。
2. **不要 Nerd Font 图标**：减成纯地区 VF 包 `FilideFontSC-VF.zip` / `FilideFontTC-VF.zip`（`JP` / `KR` 无原生 VF，选对应静态 ZIP）。
3. **不要 CJK 中日韩字形**：减成 `FilideFontNF-VF.zip`。
4. **既不要 NF 也不要 CJK**：减成 `FilideFont-VF.zip`（内含 `FilideFont-VF.ttf` 与网页端 `FilideFont-VF.woff2`）。
5. **终端图标重叠 / 必须严格单格**：换 `FilideFont-NFM.zip`（`600/600` 单格，Release 提供基础版 10 档静态［5 直立 + 5 斜体］）。
6. **旧软件不支持 VF**：下对应区域的静态 ZIP（全系列统一为 **10 档静态［5 直立 + 5 斜体］**，其中 NF/CJK 斜体为拉丁倾斜、汉字/图标直立；纯基础版 `FilideFont.zip` 同时含 WOFF2）。

> `CJK` 全集版（`U+4E00–U+9FFF` + 假名 + 谚文）与 `NFM-CJK` 可通过下方统一构建命令本地生成；比例宽度实验版 `Filide Font Text` 同样不进入 Release，可通过 `scripts/builders/build_text.py` 本地自建。

## 本地构建、校验与打包

### 1. 环境依赖

- **Python** 3.10+（推荐 3.11；Windows 上使用 `python` 或 `py -3` 替代 `python3`）
- **`curl` / `unzip` / `7z`**（仅在拉取上游 CJK / Nerd Fonts 源字体时需要；Debian/Ubuntu：`sudo apt-get install -y p7zip-full`；Windows：`winget install 7zip.7zip`）
- **Node.js** 18+（仅在手动修改 HTML 动态引擎并运行 `sync_overrides.mjs` 时需要）

```shell
pip install -r requirements.txt
```

#### 使用 Docker（免配本地环境）

仓库自带 `Dockerfile`，默认启动 `scripts/build_interactive.py` 交互向导；通过 `-v` 挂载 `dist/` 与 `sources/`，上游源字体只需下载一次，生成结果直接落回本地目录：

```shell
# 构建镜像
docker build -t filide-font-builder .

# 启动交互式构建向导
docker run --rm -it \
  -v "$(pwd)/dist:/app/dist" \
  -v "$(pwd)/sources:/app/sources" \
  filide-font-builder

# 或直接指定命令行参数（例如全字重 + 可变字体）
docker run --rm \
  -v "$(pwd)/dist:/app/dist" \
  -v "$(pwd)/sources:/app/sources" \
  filide-font-builder python3 scripts/build.py --weights all --vf
```

### 2. 拉取上游源字体（构建 CJK / NF 版本前执行）

```shell
# CJK 上游源字体（保存到 sources/，已加入 .gitignore）
mkdir -p sources/rhr_jp sources/rhr_kr sources/nf_symbols
curl -fsSL -o sources/WenYuanRoundedSCVF.ttf \
  https://raw.githubusercontent.com/takushun-wu/WenYuanFonts/main/vf/WenYuanRoundedSCVF.ttf
curl -fsSL -o sources/ChironGoRoundTCVF.ttf \
  https://raw.githubusercontent.com/chiron-fonts/chiron-go-round-tc/release/VAR_TTF/ChironGoRoundTCVF.ttf

curl -fsSL -o sources/RHR-JP-0.990.7z \
  https://github.com/CyanoHao/Resource-Han-Rounded/releases/download/v0.990/RHR-JP-0.990.7z
7z e -y -osources/rhr_jp sources/RHR-JP-0.990.7z \
  ResourceHanRoundedJP-Light.ttf ResourceHanRoundedJP-Normal.ttf \
  ResourceHanRoundedJP-Regular.ttf ResourceHanRoundedJP-Medium.ttf ResourceHanRoundedJP-Bold.ttf

curl -fsSL -o sources/RHR-KR-0.990.7z \
  https://github.com/CyanoHao/Resource-Han-Rounded/releases/download/v0.990/RHR-KR-0.990.7z
7z e -y -osources/rhr_kr sources/RHR-KR-0.990.7z \
  ResourceHanRoundedKR-Light.ttf ResourceHanRoundedKR-Normal.ttf \
  ResourceHanRoundedKR-Regular.ttf ResourceHanRoundedKR-Medium.ttf ResourceHanRoundedKR-Bold.ttf

# Nerd Fonts v3.5.1 符号字体（保存到 sources/nf_symbols/）
curl -fsSL -o sources/NerdFontsSymbolsOnly.zip \
  https://github.com/ryanoasis/nerd-fonts/releases/download/v3.5.1/NerdFontsSymbolsOnly.zip
unzip -o -q sources/NerdFontsSymbolsOnly.zip -d sources/nf_symbols
```

**Windows (PowerShell)**：

```powershell
# 创建目录（保存到 sources/，已加入 .gitignore）
New-Item -ItemType Directory -Force -Path sources/rhr_jp, sources/rhr_kr, sources/nf_symbols | Out-Null

# CJK 上游源字体
curl.exe -fsSL -o sources/WenYuanRoundedSCVF.ttf `
  https://raw.githubusercontent.com/takushun-wu/WenYuanFonts/main/vf/WenYuanRoundedSCVF.ttf
curl.exe -fsSL -o sources/ChironGoRoundTCVF.ttf `
  https://raw.githubusercontent.com/chiron-fonts/chiron-go-round-tc/release/VAR_TTF/ChironGoRoundTCVF.ttf

# RHR JP / KR（需先安装 7-Zip，若不在 PATH 请改为 "& 'C:\Program Files\7-Zip\7z.exe'"）
curl.exe -fsSL -o sources/RHR-JP-0.990.7z `
  https://github.com/CyanoHao/Resource-Han-Rounded/releases/download/v0.990/RHR-JP-0.990.7z
7z e -y -osources/rhr_jp sources/RHR-JP-0.990.7z `
  ResourceHanRoundedJP-Light.ttf ResourceHanRoundedJP-Normal.ttf `
  ResourceHanRoundedJP-Regular.ttf ResourceHanRoundedJP-Medium.ttf ResourceHanRoundedJP-Bold.ttf

curl.exe -fsSL -o sources/RHR-KR-0.990.7z `
  https://github.com/CyanoHao/Resource-Han-Rounded/releases/download/v0.990/RHR-KR-0.990.7z
7z e -y -osources/rhr_kr sources/RHR-KR-0.990.7z `
  ResourceHanRoundedKR-Light.ttf ResourceHanRoundedKR-Normal.ttf `
  ResourceHanRoundedKR-Regular.ttf ResourceHanRoundedKR-Medium.ttf ResourceHanRoundedKR-Bold.ttf

# Nerd Fonts v3.5.1 符号字体
curl.exe -fsSL -o sources/NerdFontsSymbolsOnly.zip `
  https://github.com/ryanoasis/nerd-fonts/releases/download/v3.5.1/NerdFontsSymbolsOnly.zip
Expand-Archive -Path sources/NerdFontsSymbolsOnly.zip -DestinationPath sources/nf_symbols -Force
```

### 3. 构建命令

**推荐：交互式向导**（一问一答按需组合基础版 / CJK / NF / VF / `Filide Font Text`，确认前展示摘要与最终命令，零额外依赖）：

```shell
python3 scripts/build_interactive.py            # 交互式选择并执行构建
python3 scripts/build_interactive.py --dry-run  # 仅预览最终命令，不实际构建
```

也可以直接调用 `scripts/build.py` 命令行参数；`scripts/build.py` 统一入口参数说明（不传参数时默认仅构建基础版并自动同步预览 HTML；Windows 上将下方命令中的 `python3` 替换为 `python` 或 `py -3` 即可）：

| 参数 | 取值 / 类型 | 说明 |
| :--- | :--- | :--- |
| `--region` | `sc` / `tc` / `jp` / `kr` / `all` | 轻量地区 CJK 版（`GB2312` / `Big5` / `JIS` / `Korean`，`all` 为全部 4 区），不区分大小写 |
| `--cjk` | `[sc\|tc\|jp\|kr\|all]`（可选值） | CJK 全集版（`U+4E00–U+9FFF` + 假名 + 谚文）；可写 `--cjk SC`、`--cjk all` 或 `--cjk --region all` |
| `--nf` | 开关 | 叠加 Nerd Fonts v3.5.1 双格图标（`1200/900`，与 `--nfm` 互斥） |
| `--nfm` | 开关 | 叠加 Nerd Fonts v3.5.1 严格单格图标（`600/600`，与 `--nf` 互斥） |
| `--weights` | 列表 / `3tier` / `all` / `none` | 指定静态字重（如 `Light,Regular,Bold,Italic`）；`all` 为 10 档（5 直立 + 5 斜体），`3tier` 为 3 档直立 |
| `--vf` | 开关 | 同步构建可变字体（支持基础版、NF、`SC/TC`、`CJK-SC/TC`；`JP/KR` 自动跳过） |
| `--skip-base` | 开关 | 跳过基础版重编，直接复用 `dist/` 中已有产物 |
| `--all` | 开关 | 一键构建完整 Release 矩阵（基础版、`NF/NFM`、`SC/TC/JP/KR` 10 档 + `SC/TC` VF、`NF-CJK`）并打包 17 个 ZIP |
| `--no-woff2` | 开关 | 跳过派生版 WOFF2 导出，加快本地构建 |

```shell
# 基础版：可变字体、10 档静态字重（TTF + WOFF2）、JSON 元数据，并自动同步 filide-font-specimen.html
python3 scripts/build.py

# 统一入口（可组合 --nf/--nfm、--region、--cjk、--weights、--vf、--skip-base、--no-woff2）
python3 scripts/build.py --skip-base --nf --weights all --vf         # 纯 NF + 10 档静态 + VF
python3 scripts/build.py --skip-base --region sc --weights 3tier --vf  # 轻量简体（GB2312）+ 3 档 + VF
python3 scripts/build.py --skip-base --nf --cjk SC --vf              # 全集简体 CJK + NF + VF（不编静态）
python3 scripts/build.py --skip-base --region all --weights all --vf   # 全部 4 个轻量地区 + 10 档 + SC/TC VF
python3 scripts/build.py --skip-base --nf --region all --weights all # 全部 4 个轻量地区 + NF + 10 档静态
python3 scripts/build.py --skip-base --cjk all --weights all --vf      # 全部 4 个 CJK 全集 + 10 档 + SC/TC VF
python3 scripts/build.py --skip-base --nf --cjk all --weights all      # 全部 4 个 CJK 全集 + NF + 10 档静态
python3 scripts/build.py --all --no-woff2                            # 一键构建并打包全部 17 个 Release ZIP

# 单独调用子脚本：CJK 轻量版 / 全集版 / Nerd Font 版
python3 scripts/builders/build_cjk.py --variant all
python3 scripts/builders/build_cjk.py --variant sc --weights all --vf         # 支持 --weights 3tier / all / none 与 --vf
python3 scripts/builders/build_cjk.py --variant jp --no-trim-stubs            # 保留 RHR 原始底脚出头
python3 scripts/builders/build_cjk.py --variant all-full
python3 scripts/builders/build_nf.py --variant all

# 单独同步预览 HTML（build.py 结尾会自动调用，无需手动重复执行）
python3 scripts/tools/sync_specimen.py
```

### 4. 校验、打包与预览图

```shell
# 自动化校验（版本元数据、步宽、gvar、WOFF2、字符块、HTML 同步及 28 组 uharfbuzz 连字回归）
python3 scripts/verify.py

# 生成 Release 17 个 ZIP（6 VF + 11 静态，均含 LICENSE）及 .sha256 到 dist/release/
python3 scripts/package_release.py --group all     # 也可指定: base / sc / tc / jp / kr

# 从 dist/ 编译好的 TTF 重新渲染全部七张 2× Retina 展示图（也可指定子集如: cjk nf）
python3 scripts/render_readme_images.py
```

## 预览页使用说明

直接用浏览器打开 `filide-font-specimen.html`（完全离线可用）：

- 在顶部文本框输入任意代码、手写斜体词组或全角中文标点，实时观察连字、无限延伸与 **2× 全角布局网格**。
- 通过滑块自由调节 **字号**、**线宽**、**字距**、**颜色**，并支持一键开关 **连字**、**斜体** 与 **网格参考线**。
- 内置 **OpenType 特性** 交互开关栏（`zero`、`ss03`–`ss05`、`cv01`–`cv11`、`cv30`–`cv49`），按零与风格集、数字、字母、符号分组排序，实时渲染变体轮廓并支持 **重置** 与一键 **复制 CSS**（`font-feature-settings`）。
- 字符目录细分为 **21 个可折叠分组**（默认仅展开 `A–Z`），支持按字符或码点实时搜索并自动展开匹配分组；点击任意字符或连字卡片可打开放大检查器（全角字符自动以 `2×` viewBox 渲染），并支持复制或下载单字 SVG。

## 更新记录

完整字体更新记录见 **[CHANGELOG.md](CHANGELOG.md)**。

## 许可证与上游声明

**Filide Font**（含基础拉丁/符号版及各 CJK 衍生版本）均按 **SIL Open Font License, Version 1.1（OFL-1.1）** 授权分发。

- **Filide Font**  
  Copyright (c) 2026, FloranceYeh (`https://github.com/FloranceYeh/Filide-Font`), with Reserved Font Name `"Filide Font"`.  
  许可证全文见 [LICENSE](LICENSE)。

### 上游 CJK 字体版权与许可声明

各 CJK 衍生版本（`Filide Font SC / TC / JP / KR` 及 `Filide Font CJK SC / TC / JP / KR`）在构建时从以下开源字体提取并重新缩放/对齐部分 CJK 字形，均严格遵循 **SIL Open Font License, Version 1.1** 继续分发，且**未使用任何上游保留字体名称（Reserved Font Name）**：

- **WenYuan Rounded SC**（用于 `SC` / `CJK SC`）  
  Copyright (c) 2024-2026, Takushun Wu (`https://github.com/takushun-wu/`), with Reserved Font Name `'WenYuan Rounded'`, `'文源圆体'`.  
  This font set contains glyphs from other fonts, the original authors of which own the copyright of the corresponding glyphs.  
  Licensed under the SIL Open Font License, Version 1.1. 来源仓库：[takushun-wu/WenYuanFonts](https://github.com/takushun-wu/WenYuanFonts)

- **Chiron GoRound TC**（用于 `TC` / `CJK TC`）  
  Copyright 2024-2026 Tamcy / The Chiron GoRound TC Project Authors (`https://github.com/chiron-fonts/chiron-go-round-tc`).  
  Portions © 2014-2025 Adobe (`http://www.adobe.com/`), with Reserved Font Name `'Source'`.  
  Licensed under the SIL Open Font License, Version 1.1. 来源仓库：[chiron-fonts/chiron-go-round-tc](https://github.com/chiron-fonts/chiron-go-round-tc)

- **Resource Han Rounded JP / KR**（用于 `JP` / `CJK JP` / `KR` / `CJK KR`）  
  Copyright © 2018—2019 Cyano Hao. Portions © 2014, 2015, 2018 Adobe (`http://www.adobe.com/`), with Reserved Font Name `'Source'`.  
  字体软件按 SIL Open Font License, Version 1.1 授权（上游仓库构建脚本按 MIT License 授权）。来源仓库：[CyanoHao/Resource-Han-Rounded](https://github.com/CyanoHao/Resource-Han-Rounded)

- **Nerd Fonts（`SymbolsNerdFontMono-Regular.ttf`，用于 `NF` / `NFM`）**  
  Copyright (c) 2014 Ryan L McIntyre (`https://github.com/ryanoasis/nerd-fonts`).  
  Nerd Fonts 聚合脚本及对应图标集遵循 MIT License（各子图标库保留其原许可证）。来源仓库：[ryanoasis/nerd-fonts](https://github.com/ryanoasis/nerd-fonts)（`v3.5.1`）

> 根据 SIL OFL-1.1 第 2、3、5 条，上述任何修改/衍生字体不得单独出售，分发时须保留对应版权与许可声明，且不得将上游作者名称用于宣传或背书。
