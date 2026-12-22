[English](README.md) · [简体中文](README.zh-CN.md) · [第 034 条](../README.zh-CN.md#r034)

# 395 点、围长为 6 的四色临界忠实单位距离图

[七页英文论文](main.pdf) · [LaTeX 主文件](main.tex) · [参考文献](refs.bib) · [已编译书目](main.bbl) · [原始六页笔记](../Unit395.pdf)

这篇论文整理了原档案中的四张图。附录 A 给出 395 点图的完整组合数据，第 2 节证明三染色可扩张的充要条件，第 3、4 节分别处理有限核验与精确几何。首页仅与指定的构造比较。最小点数与首创性仍待研究。

**状态**　研究草稿，尚未提交 arXiv，未获项目外独立复核。原稿未列个人署名，本版保留空白，在第 5 节注明计算贡献。数字沿用已有证书报告，本次整理未重新计算。

## 构建论文

在本目录运行 `latexmk -pdf main.tex`，TeX Live 需包含 newtx 和 TikZ。图形直接写在 TeX 中。保留随附的 `main.bbl` 时也可直接运行两遍 `pdflatex main.tex`。如修改了参考文献，请在首次编译后运行 `bibtex main` 并继续编译两遍。

## 检查证据

[下载固定版本证明包](https://raw.githubusercontent.com/ArtificialZeng/AI-Has-Taste/6f46223f8687f022177b02005b5c314b04dfdc76/studies/UnitDistance/Unit395-proof.zip)，解压进入含 `check_all.py` 的目录，用 Python 3.9 或更新版本执行 `python3 check_all.py`。可选命令 `lean formal/Proof.lean` 使用 Lean 4.32.2 的受信原生计算核验组合部分。精确几何另行检查。两套内部核验程序共用输入数据。

压缩包 SHA-256

```
37b023dcde1f9b41e29dd44f00ff05c137ce315b85cc86c415342f7345f59cb9
```
