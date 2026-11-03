---
title: LaTeX之documentclass
date: 2025-05-26T23:15:47+08:00
categories:
  - 编程语言
tags:
  - LaTeX
  - documentclass
series: [LaTeX]
series_weight: 3
topics: [LaTeX, documentclass, 文档类, 排版, 文档结构]
description: 本文主要介绍了documentclass命令中使用的几个默认文档类，包括article、report以及book。
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
每个LaTeX文档都是以命令开始并且以命令结尾。

LaTeX会忽略`\end{document}`之后的内容。

源码文件中处于`\begin{document}`之前的属于**前导**。

**前导中的第一个命令必须是`\documentclass[<选项>]{<文档类>}`**。该命令接受一个强制参数，该参数是LaTeX内置的预定义文档类之一（也可以是第三方包提供的扩展文档类）。

在本教程中，我们将解释和探讨这些文档类的差异和相似之处，以及每个类应该用于什么目的。我们还将讨论`documentclass`命令所接受的**多个可选参数**，这些参数可用于自定义我们文档的外观。
<!--more-->
## 文档类

文档类主要用来定义文档的整体布局和样式。下面将详细给出不同文档类的相关配置。

LaTeX给出的标准文档类：

| LaTeX文档类  | 用途                                 |
| :-------- | ---------------------------------- |
| `article` | 适用于短文、学术论文、技术文档、简报等不需要复杂章节结构的文档    |
| `report`  | 适用于较长的文档，支持分章节，但通常用于单面打印           |
| `book`    | 专为书籍涉及，支持复杂的章节结构（如前言、正文、附录）和双面打印布局 |
| `slides`  | 幻灯片                                |
| `letter`  | 专用于写信                              |

### 结构差异

|      特性       | `article`                      | `report`       | `book`                                                   |
| :-----------: | ------------------------------ | -------------- | -------------------------------------------------------- |
|     章节命令      | 仅`\section{}`和`\subsection{}`等 | 支持`\chapter{}` | 支持`\chapter{}`                                           |
|      分页       | 章节后不分页                         | 每章从新页开始        | 每章从奇数页开始（可选空白页）                                          |
| 分卷（`\part{}`） | 单独分页                           | 单独分页           | 独立部分，可跨章节                                                |
|     特殊结构      | 无                              | 无              | 支持`\frontmatter`、`\mainmatter`、`\appendix`、`\backmatter` |

`book`的特殊结构：
1. `\frontmatter`：用于前言、目录，页码为罗马数字。
2. `\mainmatter`：正文开始，页码重置为阿拉伯数字。
3. `\appendix`：附录部分，章节编号为字母（A、B、C）。
4. `\backmatter`：后记、参考文献等，章节不编号。

### 页面布局

|   特性   | `article`     | `report`      | `book`             |
| :----: | ------------- | ------------- | ------------------ |
| 默认纸张方向 | 单面（`oneside`） | 单页（`oneside`） | 双页（`twoside`）      |
|  页眉页脚  | 简单样式          | 简单样式          | 奇偶页不同（章节标题/作者）     |
| 空白页处理  | 无             | 无             | 自动插入空白页以确保章节起始于奇数页 |

### 标题页

1. `article`：默认无标题页，需要通过`\maketitle`生成简单标题，或手动设计。
2. `report`和`book`：默认包含标题页（通过`\maketitle`生成），适合正式的文档。

### 目录生成

三者均支持`\tableofcontents`，但`book`会在`\frontmatter`中自动处理目录页码，而`report`和`article`直接使用阿拉伯数字。

### 示例

下面给出了使用这几个文档类的实例，首先`article`的示例：

```latex
%============= article =============
\documentclass{ctexart}
\title{这是一个标题}
\begin{document}
	\maketitle
	\section{Introduction}
	\subsection{Description}
	内容...
\end{document}
```

![documentclass之article文档类](documentclass之article文档类.png)

接下来是`report`类的示例，在`report`文档类中具有独立标题页

```latex
%============= report ==============
\documentclass{ctexrep}
\title{这是一篇报道}
\begin{document}
	\maketitle
	\tableofcontents
	\chapter{Introduction}
	内容...
\end{document}
```

![documentclass之report文档类之标题页](documentclass之report文档类之标题页.png)

![documentclass之report文档类之目录](documentclass之report文档类之目录.png)

![documentclass之report文档类之正文](documentclass之report文档类之正文.png)

下面是`boot`文档类的示例，该文档类支持附录

```latex
%============= book ================
\documentclass{ctexbook}
\begin{document}
	
	% ===== 前言部分 =====
	\frontmatter % 开启前言（页码用罗马数字）
	
	% 标题页
	\title{书籍标题}
	\author{作者姓名}
	\date{\today}
	\maketitle
	
	% 版权页（可选）
	\thispagestyle{empty}
	\vspace*{\fill}
	\begin{center}
		\textcopyright\ 2023 作者姓名\\
		保留所有权利
	\end{center}
	\cleardoublepage
	
	% 献词页（可选）
	\chapter*{献给我的家人}
	\thispagestyle{empty}
	\begin{center}
		{\itshape 感谢你们的支持...}
	\end{center}
	\cleardoublepage
	
	% 目录
	\tableofcontents
	
	% 前言/序言内容
	\chapter*{前言} % 星号表示不编号
	\addcontentsline{toc}{chapter}{前言} % 手动添加到目录
	\markboth{前言}{前言} % 设置页眉
	
	% ===== 正文部分 =====
	\mainmatter % 开启正文（页码用阿拉伯数字）
	
	\chapter{绪论}
	正文从这里开始...
	
	% ===== 附录部分 =====
	\appendix
	\chapter{数据附录}
	
	% ===== 后记部分 =====
	\backmatter
	\chapter*{后记}
	\addcontentsline{toc}{chapter}{后记}
	
\end{document}

```

![documentclass之book文档类的目录](documentclass之book文档类的目录.png)
## 参考文档

1. [Your Guide to documentclass LaTeX: Types and options - LaTeX-Tutorial.com](https://latex-tutorial.com/documentclass-latex/)
2. [文档类 | LaTeX教程](https://www.latexstudio.net/LearnLaTeX/lesson/05.html)
3. [latex documentclass 及相关布局 - 知乎](https://zhuanlan.zhihu.com/p/247888156)