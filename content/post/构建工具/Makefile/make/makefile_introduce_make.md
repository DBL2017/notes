---
title: "Makefile（一）|make简介"
date: 2022-01-27T23:07:25+08:00
categories: [构建工具]
tags: [Makefile, makefile, make]
series: [Make]
series_weight: 1
description: make简介
draft: false
toc: false
---

`make`能够自动识别大型应用程序中哪些部分需要重新编译，并且会自动编译它们。
<!--more-->

`make`并不局限于`C`语言，任何语言的编译器可以通过`shell`命令执行，那就可以使用`make`。

`make`不仅仅用于应用程序，它也适用于其他任务，该任务中的某些文件必须在其他文件发生改动时自动更新。

在项目中使用`make`的前提是需要提供一个用来保存项目中各文件之间关系以及更新每个文件的命令的文件，该文件命名为`makefile`。在一个应用程序中，可执行文件由目标文件生成，目标文件通过编译源文件生成。

**每当源文件发生变更时，`make`会根据`makefile`和文件的最后修改时间来决定哪些文件需要更新。**
