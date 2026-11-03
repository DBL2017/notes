---
title: Makefile简介
date: 2022-01-27T23:08:58+08:00
categories:
  - 工具使用
tags:
  - Makefile
series:
  - Make
series_weight: 2
topics: [GNU Make, Makefile, 目标文件, 依赖关系, 编译链接]
description: Makefile简介
draft: false
toc: true
---

`Makefile`文件告诉`make`如何编译和链接一个程序。
<!--more-->

`make`编译3条规则：

* 如果源文件发生改变，那么该源文件必须重新编译。
* 如果头文件发生改变，那么包含该头文件的源文件必须重新编译。每次编译都会产生一个源文件对应的目标文件。
* 如果源文件重新编译，那么所有目标文件，无论是之前编译保留的还是新编译的，都必须重新链接生成新的可执行文件。

## 规则介绍

`makefile`由规则`rules`组成，`rules`模式如下所示：

~~~Makefile
target... : prerequisites...
    recipe
    ...
    ...
~~~

* `target`通常是程序生成文件名，比如可执行文件或目标文件，也可以是要执行操作的名，比如`clean`。
* `prerequisite`通常作为生成`target`的输入文件。`target`通常依赖于多个文件。
* `recipe`是`make`要执行的动作。`recipe`可以有一行或多行命令。**`recipe`的每行命令必须以`tab`开头。**

通常`recipe`存在于拥有`prerequisites`的规则中，并且当`prerequisites`发生变化时重新生成`target`。然而`recipe`有时也存在于没有`prerequisites`的规则中，比如`clean`。

规则`rule`诠释了合适以及如何执行命令来生成目标文件。`make`根据`prerequisites`执行`recipe`来生成或更新`target`。

一个`makefile`也可以包含规制之外的文本，但是简单的`makefile`仅需要包含规则即可。

## 简单的Makefile

下面是一个简单的`makefile`文件，描述了一个由8个目标文件生成的可执行文件`edit`，这8个目标文件依赖于8个`C`源文件和3个头文件。

在这个例子中，每个`C`源文件都包含头文件`defs.h`，只有定义编辑命令的源文件包含头文件`command.h`，只有更改编辑器缓冲区的源文件包含头文件`buffer.h`。

~~~Makefile
edit : main.o kbd.o command.o display.o \
       insert.o search.o files.o utils.o
        cc -o edit main.o kbd.o command.o display.o \
                   insert.o search.o files.o utils.o

main.o : main.c defs.h
        cc -c main.c
kbd.o : kbd.c defs.h command.h
        cc -c kbd.c
command.o : command.c defs.h command.h
        cc -c command.c
display.o : display.c defs.h buffer.h
        cc -c display.c
insert.o : insert.c defs.h buffer.h
        cc -c insert.c
search.o : search.c defs.h buffer.h
        cc -c search.c
files.o : files.c defs.h buffer.h command.h
        cc -c files.c
utils.o : utils.c defs.h
        cc -c utils.c
clean :
        rm edit main.o kbd.o command.o display.o \
           insert.o search.o files.o utils.o
~~~

可以使用“\”将过长的行分为两行，以便于阅读。

在这个例子中，`target`包括可执行文件`edit`和所有目标文件。

`prerequisites`是类似于`main.c`和`defs.h`的文件。每个`*.o`文件既是`target`也是`prerequisites`。

`recipes`包含`cc -c main.c`等。

没有任何`prerequisites`的动作名的`target`被称为伪目标`.phony target`，例如`clean`。

## make如何执行Makefile

默认情况下，`make`从第一个非“.”开头的`target`来处理。这个`target`被称为默认`target`。可以通过变量`.DEFAULT_GOAL`来指定默认`target`。

在上节的例子中，默认的`target`就是可执行文件`edit`。

当执行命令`make`时，`make`就会读取当前目录下的`makefile`并执行第一条规则。在上节的例子中，第一条规则时链接生成可执行文件`edit`，但是`make`在执行这条规则之前，必须执行其`prerequisites`的规则，这儿是目标文件。这些目标文件都有各自的规则，都是通过编译源文件来生成的目标文件。

如果`prerequisites`中的任何源文件或头文件比目标文件新，或者目标文件不存在，都需要重新编译生成目标文件。

执行其他规则的原因是这些规则是最终目标的`prerequisites`，如果这些规则不是最终目标的`prerequisites`，那么这些规则不会被执行，除非告诉`make`执行的目标，例如`make clean`。

## 变量会使Makefile简化

在之前的例子中，有两次在规则中将所有的`*.o`目标文件列出来，这种重复很容易出错。可以定义字符串变量来替换这些目标文件。

~~~Makefile
edit : main.o kbd.o command.o display.o \
              insert.o search.o files.o utils.o
        cc -o edit main.o kbd.o command.o display.o \
                   insert.o search.o files.o utils.o
~~~

在标准的`Makefile`中都会有一个名为`objects`、`OBJECTS`、`objs`、`OBJS`、`obj`或`OBJ`的变量，这是所有目标文件名的列表。例如，

~~~Makefile
objects = main.o kbd.o command.o display.o \
          insert.o search.o files.o utils.o
~~~

在需要使用目标文件列表的地方可以使用`$(objects)`来代替。

~~~Makefile
objects = main.o kbd.o command.o display.o \
          insert.o search.o files.o utils.o

edit : $(objects)
        cc -o edit $(objects)
main.o : main.c defs.h
        cc -c main.c
kbd.o : kbd.c defs.h command.h
        cc -c kbd.c
command.o : command.c defs.h command.h
        cc -c command.c
display.o : display.c defs.h buffer.h
        cc -c display.c
insert.o : insert.c defs.h buffer.h
        cc -c insert.c
search.o : search.c defs.h buffer.h
        cc -c search.c
files.o : files.c defs.h buffer.h command.h
        cc -c files.c
utils.o : utils.c defs.h
        cc -c utils.c
clean :
        rm edit $(objects)
~~~

## make自动推断recipes

没有必要详细写出编译每个`C`源文件的方法，因为`make`能够自动推断出：`make`有一条隐含规则即使用`cc -c`命令从相应名称的`.c`文件生成对应的`.o`文件。例如，`recipe`会使用命令`cc -c main.c -o main.o`编译`main.c`生成`main.o`。因此我们可以省略生成目标文件规则中的`recipe`。

当使用这种方式自动生成`.o`文件时，相应名称的`.c`文件会自动被添加到`prerequisites`中，因此我们可以在`prerequisites`中省略掉相应的`.c`文件。

~~~Makefile
objects = main.o kbd.o command.o display.o \
          insert.o search.o files.o utils.o

edit : $(objects)
    cc -o edit $(objects)

main.o : defs.h
kbd.o : defs.h command.h
command.o : defs.h command.h
display.o : defs.h buffer.h
insert.o : defs.h buffer.h
search.o : defs.h buffer.h
files.o : defs.h buffer.h command.h
utils.o : defs.h

.PHONY : clean
clean :
    rm edit $(objects)
~~~

## Makefile的另一种风格

当`makefile`中的目标文件都是通过隐含规则生成的，那么该`makefile`可以采用另一种风格。即可以通过`prerequisites`进行分组，而不是通过`target`。

~~~Makefile
objects = main.o kbd.o command.o display.o \
          insert.o search.o files.o utils.o

edit : $(objects)
        cc -o edit $(objects)

$(objects) : defs.h
kbd.o command.o files.o : command.h
display.o insert.o search.o files.o : buffer.h
~~~

## 清理目录的规则

`Makefile`除了编译程序还可以做一些其他事情，比如删除所有目标文件和可执行文件，以使目录干净。

~~~Makefile
.PHONY : clean
clean :
        -rm edit $(objects)
~~~

`.PHONY`可以防止和名为`clean`的文件产生混淆，因为`clean`不是`edit`的`prerequisites`，因此`make`不携带任何参数时是不会执行`clean`的，只有当`make`指定具体`target`，会在`.PHONY`中进行查找。

这种规则不能放在`Makefile`的头部，因为这种规则不能作为默认规则被执行。
