---
title: 编写Recipe
date: 2022-01-27T23:46:08+08:00
categories:
  - 工具使用
tags:
  - Makefile
series:
  - Make
series_weight: 5
topics: [GNU Make, Recipe, Shell, Makefile, 构建工具]
description: 
draft: false
toc: true
---

规则中的`recipe`由一条或多条`shell`命令组成， 并会按照顺序执行。

通常，这些命令执行的结果就是更新`target`。

Linux用户可以使用多种不同的`shell`程序，但`Makefile`中的`recipe`是由`/bin/sh`来解释。
<!--more-->

## `Recipe`语法

`Makefile`最不同寻常的是一个文件中有两种语法。大部分内容都是用的是`make`语法，但是`recipe`是由`shell`来解释的，因此需要使用`shell`语法编写。

`make`不需要解释`shell`语法，只需要将`recipe`翻译之后传递给`shell`即可。

`recipe`的每行都以`tab`或`.RECIPEPREFIX`变量指定的字符开始。处于规则上文中，并以`tab`开始的行会被当做规则的`recipe`。空行或注释行可以出现`recipe`中，但是会被忽略。

**在规则中的`recipe`有以下方式：**

* 以`tab`开头的空行不是空白，而是一个空的`recipe`。
* `recipe`中的注释不是`make`注释，是否是注释需要有执行的`shell`来决定。
* 规则上文中的以`tab`开头的行中的变量定义会被当做`recipe`的一部分，而不是`make`变量定义，会被传递给`shell`。
* 规则上文中的以`tab`开头的行中的条件表达式（如`ifreq`和`ifeq`）会被当做`recipe`的一部分，传递给`shell`。

### 分离`recipe`行

`make`会检查`recipe`每行的换行符之间是否有`\`，如果有`\`，那么会将其当做单个配方行，并将调用一个`shell`实例来运行。

~~~Makefile
all :
    @echo no\
space
    @echo no\
    space
    @echo one \
    space
    @echo one\
     space

# make会将其当做下面四条shell命令
nospace
nospace
one space
one space
~~~

### 配方中使用变量
