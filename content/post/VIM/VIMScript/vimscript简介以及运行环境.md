---
title: "Vimscript简介以及运行环境（一）"
date: 2022-06-21T14:44:39+08:00
categories: [VIM, VIMScript]
tags: [vim, vimscript]
description:
draft: false
toc: false
---

Vimscript是一种强大的脚本语言，能够用来修改或扩展vim编辑器。使用Vimscript可以用来创建新工具、简化任务、甚至修改编辑器的现有功能。
<!--more-->

## 开发环境

Ubuntu22.04 x86_64环境：

`sudo apt install vim`会默认安装vim8。

在`.vimrc`中配置运行快捷键，配置完成之后按键<F12>可以直接运行代码, 运行结果可以在底部：
~~~vimrc
inoremap <F12> <ESC>:w!<CR>:so %<CR>
nnoremap <F12> :w!<CR>:so %<CR>
~~~

![](../vimscript%E7%AE%80%E4%BB%8B%E4%BB%A5%E5%8F%8A%E8%BF%90%E8%A1%8C%E7%8E%AF%E5%A2%83/Vimscript%E8%BF%90%E8%A1%8C%E7%A4%BA%E4%BE%8B.png)

## 如何运行Vimscript

Vimscript由您在命令行模式下运行的命令组成，实际上只是包含一些vim命令的文件。

运行Vimscript有两种方式：

1. 在命令模式下运行脚本中的每行，运行前需要前缀“:”。
2. 通过`:source`命令执行脚本文件，脚本文件以`.vim`后缀结尾。

在使用Vimscript进行开发时，可以创建一个名为`*.vim`的文件，然后打开vim，在vim的命令行中执行`:source <filename>`来执行该脚本或者使用`:source %`（%表示当前文件）。

## 简单示例

下面是一个命令行模式运行的Vim脚本，运行时需要在命令模式下逐行输入。

~~~vimrc
:let i = 1
:while i < 5
:  echo "count is" i
:  let i += 1
:endwhile
~~~

也可以去掉`:`然后保存到`*.vim`文件中再通过`:source`命令运行。

说明：

1. 第一行通过`let`命令定义了一个变量并赋值，通用格式是`:let {variable} = {expression}`。
2. 第二行通过`:while`命令开始一个循环。通用格式如下：

~~~vimrc
:while {condition}
:   {statments}
:endwhile
~~~

可以使用下面的命令代替：

~~~vim
:for i in range(1,4)
:   echo "count is" i
:endfor
~~~

整数种类分为10进制、16进制（0x开头）和8进制（0开头）
~~~vimrc
:echo 0x7f 036
:echo 0x7f - 036
~~~