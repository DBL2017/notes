---
title: vim删除空行、行首、行尾的空格
date: 2024-06-03T13:10:26+08:00
categories:
  - 工具使用
tags:
  - NVIM
series: 
series_weight: 0
topics: [Vim, Neovim, 空白字符, 正则表达式, 文本编辑]
description: vim、nvim删除空行、删除行首空格、删除行尾空格。
draft: false
toc: true
mathjax: true
hiddenFromHomePage: false
stickyHomePage: false
---
记录一下vim操作空白字符的相关方式，现在包括删除空行、删除行首空格以及删除行尾空格。
<!--more-->

## 删除空行

```vim
:g/^$/d
```

## 删除行首空格

```vim
:%s/^\s*//g
```

`%s`表示替换，`^`表示行首开始，`\s*`表示一个或多个空格，`//`表示替换为空，`g`表示全文。

`^\s*`表示从行首开始的所有空格。

## 删除行尾空格

```vim
:%s/\s*$//g
```

`\s*$`表示行尾的所有空格。