# 等重覆盖、染色与三层格点

[English](README.md) · [简体中文](README.zh-CN.md) · [离散数学](../../README.zh-CN.md) · [全部 103 条记录](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md)

在 n × n 棋盘上选 2n 个无三点共线的格位构成满图。前两条研究怎样重复叠放满图使每格出现次数相同，后两条改看染色和三层格点。

**研究草稿。** 此处保留原论证与计算检查材料。本次归档未独立复算，不代表外部评审或首创性确认。

**按编号跳转**　[030](#r030) · [031](#r031) · [032](#r032) · [033](#r033)

### 文件与数据

[PDF](Grid.pdf) · [离线图解](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/GridCovers/Grid.html) · [Grid-research.zip (4.7 MB)](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/GridCovers/Grid-research.zip) · [Grid67-proof.zip](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/GridCovers/Grid67-proof.zip) · [MP4 (2.5 MB)](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/GridCovers/Grid-ZH.mp4)

下载 HTML 文件后用浏览器打开。GitHub 文件页显示源代码。

## 发现与边界

<a id="r030"></a>

### 030 · 10×10 格点，最后一个无法均匀覆盖的次数是多少？

每张选 20 点且无三点共线，纸张可重复。能使每格恰好出现 r 次，当且仅当 r = 5a + 18b，a、b 为非负整数。67 是最后的空缺，68 次起全可行。

**适用范围**　独立于外部满图目录。属项目内计算机辅助证明，尚待外部复核。不能把 67 当成纸张数。

<a id="r031"></a>

### 031 · 2 至 20 阶中，哪些棋盘可以均匀覆盖？

2、4、8 阶每个正整数都能覆盖，6 阶只能覆盖偶数次，10 阶只允许 5a + 18b。其余 14 个尺寸不存在正整数均匀覆盖，甚至无法让每个位置等概率入选满图。

**适用范围**　2 至 12 阶已自行核验。13 至 20 阶依赖 Flammenkamp 公开目录的完整性。没有外推到所有更大尺寸。

<a id="r032"></a>

### 032 · 同色三点不共线，棋盘能画多大？

8、9、10 色分别构造出 14×14、16×16、17×17 染色，各比 OEIS A398007 在 2026 年 8 月 19 日附表的边长下界提高 1。

**适用范围**　和指定附表比较。三项最大值仍待确定，未向 OEIS 提交。

<a id="r033"></a>

### 033 · 三层格点中，最多能放多少个点？

确定 44 个尺寸的最大值，包括边长 3 至 32。3、5、8、9 阶分别是 16、28、47、53。其余列出的尺寸均为 6n，包括 56×56×3 中的 336 点。

**适用范围**　三维空间中包括不等距的共线点。较大尺寸使用公开平面构形。未列出的尺寸没有结论。

---

[English](README.md) · [简体中文](README.zh-CN.md) · [离散数学](../../README.zh-CN.md) · [全部 103 条记录](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md)
