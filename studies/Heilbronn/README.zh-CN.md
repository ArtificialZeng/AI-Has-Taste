# 三种容器内的海尔布隆三角形

[English](README.md) · [简体中文](README.zh-CN.md) · [离散数学](../../README.zh-CN.md) · [全部 103 条记录](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md)

先在每组点的所有三元组中取最小三角形面积，再除以容器面积。比较时固定点数和容器种类。

**研究草稿。** 此处保留原论证与计算检查材料。本次归档未独立复算，不代表外部评审或首创性确认。

![三种容器内的海尔布隆三角形](Heilbronn-ZH.png)

**按编号跳转**　[008](#r008) · [009](#r009) · [010](#r010) · [011](#r011)

### 文件与数据

[PDF](Heilbronn.pdf) · [离线图解](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/Heilbronn/Heilbronn.html) · [Heilbronn-coordinates.zip](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/Heilbronn/Heilbronn-coordinates.zip) · [Heilbronn-research.zip](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/Heilbronn/Heilbronn-research.zip) · [MP4](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/Heilbronn/Heilbronn-ZH.mp4) · [图解](Heilbronn-ZH.png)

下载 HTML 文件后用浏览器打开。GitHub 文件页显示源代码。

## 发现与边界

<a id="r008"></a>

### 008 · 海尔布隆问题，三角形内如何放点？

三角形内 10 个点数的公开下界得到提高。97 点时，最小三角形面积占比由 0.00057322658786 提高至 0.00058105104217，相对提高 1.365%。

**适用范围**　对照 Tej Stead 公开表指定版本。只证明这组坐标能达到该值，未证明最优。未向榜单投稿。

<a id="r009"></a>

### 009 · 海尔布隆问题，允许自选凸区域会怎样？

72、74、79、95 点四项公开下界均提高。74 点改进最大，按凸包面积归一化后提高 0.97961%。

**适用范围**　此处以点集自身的凸包为容器。各组点集单独优化，不与固定三角形内的数值直接排名。

<a id="r010"></a>

### 010 · 海尔布隆问题，把点限制在圆盘里呢？

74、92、98 点三项公开下界均提高，其中 98 点提高 0.85815%。74 点从改进后的凸包构形出发，仿射变换到圆盘后继续优化。

**适用范围**　三类共 17 项通过榜单本地检查程序。原构形及署名见研究包，各容器分别比较。

<a id="r011"></a>

### 011 · 97 点的两组指定构形之间最少翻转几个三角形？

147,440 个三角形中，最少且只需 2 个翻面。即使任意重编号或整体镜像也一样。另有仅翻 1 个的构形，面积下界提高 1.069%。

**适用范围**　最少两个指这两个指定点集之间改变朝向的三元组数。未证明所有能提高成绩的构形都需要两次。翻面时全局最小面积为零。

---

[English](README.md) · [简体中文](README.zh-CN.md) · [离散数学](../../README.zh-CN.md) · [全部 103 条记录](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md)
