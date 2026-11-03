---
title: 编写Makefile
date: 2022-01-27T23:09:37+08:00
categories:
  - 工具使用
tags:
  - Makefile
series:
  - Make
series_weight: 3
topics: [GNU Make, Makefile, 显式规则, 隐含规则, 变量]
description: 编写Makefile
draft: false
toc: true
---

`Makefiles`中包含5种内容，分别是显式规则、隐含规则、变量定义、指令以及注释。
<!--more-->

## Makefiles中包含什么

`Makefiles`中包含5种内容，分别是显式规则、隐含规则、变量定义、指令以及注释。

显式规则明确了何时以及如何生成`target`，它会列出`target`的所有`prerequisites`和`recipes`。

隐含规则说明了如何根据与`target`名称相应的依赖文件来生成`target`。

变量定义是指为变量指定文本字符串值得行，可以在其他地方将变量替换到文本中。

指令是`make`在读取`Makefile`时执行的某些特殊操作的指令。包括引用其他`Makefile`、决定是否根据变量值使用还是忽略相关部分（`ifdef`）等

`Makefile`以`#`开头的行是注释。如果需要字符`#`，需要进行转义`\#`。`recipes`中的注释会被传递给`shell`。

## Makefile名称

`make`默认查找文件名顺序为`GNUmakefile`、`makefile`以及`Makefile`。

通常建议使用`Makefile`，因为首字母大写名称更加明显。如果想要使用其他名称，可以手动指定名称`-f name`或`--file=name`告诉`make`。当通过`-f`或`--file`指定文件之后，`GNUmakefile`、`makefile`以及`Makefile`则不会检查读取。

## 引用其他Makefiles

`make`遇到`include`指令会停止读取当前的`makefile`，先将`include`包含的`makefile`读入。

~~~Makefile
include filenames...
~~~

`filenames`是`shell`的文件名通配符。如果为空，不会被读入也不报错。

使用`include`指令的一种情况是，不同目录下的多个程序的`makefile`使用一组通用的变量定义。

如果指定的`filenames`没有找到，则会搜索`-I`或`--include-dir`指定的目录，要是还没有找到就会搜索`/usr/local/include`。

如果`filenames`指定的文件没有找到会产生一条警告，然后继续执行。

## Makefiles变量

如果环境变量`Makefiles`变量被定义，那么`make`会优先读取`Makefiles`变量定义的文件。这个和`include`指令是相同的功能。但是默认`target`不会从这些文件中指定。当然，如果没有找到文件也不会保存。

`Makefiles`变量的调用通常是支持`make`的递归调用。

## make如何读入Makefile

`make`读入`Makefile`分为两个阶段，分别如下：

**第一阶段：**

1. 读入所有`Makefiles`。
2. 读入`include`指令引用的`Makefile`。
3. 初始化变量。
4. 推导隐含规则。
5. 为所有`target`构建依赖关系图。

**第二阶段：**

1. `make`根据依赖关系决定哪些`target`需要更新。
2. 执行`recipe`生成相应`target`。

变量的扩展阶段如下

~~~Makefile
immediate = deferred
immediate ?= deferred
immediate := immediate
immediate ::= immediate
immediate += deferred or immediate
immediate != immediate

define immediate
  deferred
endef

define immediate =
  deferred
endef

define immediate ?=
  deferred
endef

define immediate :=
  immediate
endef

define immediate ::=
  immediate
endef

define immediate +=
  deferred or immediate
endef

define immediate !=
  immediate
endef
~~~

如果变量被使用，则根据上述方式决定是立即扩展还是延迟扩展。

## 如何解析Makefiles

1. 读取完整的逻辑行，包含`\`转义的行。
2. 移除注释。
3. 如果改行是以`recipe`前缀开头并处于规则上下文中，则将其添加到当前`recipe`中，并读取下一行。
4. 展开`immediate`元素。
5. 查找分隔符，比如`:`或`=`，确定该行是赋值还是规则。
6. 读取下一行。
