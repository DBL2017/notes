---
title: "Vimscript表达式（二）"
date: 2022-06-22T10:41:18+08:00
categories: [VIM, VIMScript]
tags: [vim, vimscript]
description:
draft: false
toc: true
---

Vimscript变量名由ASCII字符、数字和下划线组成，并且不能以数字开头。
<!--more-->

## 变量

Vimscript变量一共有10种，分别是`Number, Float, String, List, Dictionary, Funcref, Special, Job, Channel, Blob`。

### 变量类型

#### Number

32位或64位有符号整数，可以是10、16（以0x或0X开头）以及8（以0b或0B开头）进制。

位数保存在变量`v:numbersize`中。

~~~vimrc
:echo v:numbersize
64
~~~

#### Float

浮点数可以写为一下两种形式：

~~~vimrc
[-+]{N}.{M}
[-+]{N}.{M}[eE][-+]{exp}
~~~

其中`{N}`和`{M}`是整数，并且必须存在。

[-+] 表示有一个可选的加号或减号。

{exp}指的是幂为10的指数。

示例如下：

~~~vimrc
123.456
+0.00001
55.0
-0.123
1.23e03
1.0E-6
-3.1416e+88
~~~

#### String

以`NUL`结尾的8位无符号字符串，使用双引号包含。

`\<xxx>` 特殊键名为“xxx”，示例：`\<C-W>`指的是CTRL+W，这个可以用于映射。

`\000`和`\x00`被指定为字符串结尾符。

#### List

有序的元素序列，元素可以是任何类型，可以通过索引号访问，可以随时添加和删除。

#### Dictionary

关联无序数组，每个元素都有一个键和一个对应的值。示例`{"blue":"#0000FF"}`

#### Funcref

对于一个函数的引用。

#### Special

特殊值：`v:false`，`v:true`，`v:none`以及`v:null`

#### Job

#### Channel

#### Blob

二进制大对象，存储任何字节序列。

示例：`0zFF00ED015DAF`，`0z`是一个空的Blob。

**`Number`和`String`可以自动转化，依赖于他们被怎么使用**，其中`0x,0X`被识别为16进制，`0O,0o`被识别为8进制，`0b`被识别为二进制。

存在问题：以0开头的字符串被用作整数时也会被识别为8进制。为了解决这个问题，可以使用内部函数`str2nr()`。字符串转Float以及Float转Number都可以使用内部函数`str2float()`和`float2nr()`。

将Number作为boolean条件判断时，0表示`FALSE`，1表示`TRUE`。在vim9中可以使用Special值`v:true, v:false`。

当`if`指令使用字符串时，非0数字开头的字符串为`TRUE`，其余为`FALSE`。对于其他对象，数字0，空字符串、空blob、空list以及空dictionary都为`FALSE`。

~~~vimrc
echo v:numbersize

let str="\<CTRL-W\>"
echo str

let dict='{"blue":"#0000FF"}'
echo dict
" 十进制
let hexStr="0x123"
echo hexStr+1
let hexStr1="0X123"
echo hexStr1+2
" 八进制
let octStr="0o123"
echo octStr+1
" 当前置为0时也会被识别为8进制
let octStr1="0123"
echo octStr1+2
" 二进制
let binaryStr="0B101"
echo binaryStr+1
let binaryStr1="0b101"
echo binaryStr+2

"str2nr()
echo str2nr("0123",10)+1
echo str2nr("0123",8)+1
echo str2nr("0123",16)+1

"v:true, v:false

if v:true
    echo v:true
endif

if v:false
    echo v:false
endif

if "foo"
    echo "executed"
endif

if "0foo"
    echo "0foo"
endif


if "1foo"
    echo "1foo"
endif

" 64
" <CTRL-W>
" {"blue":"#0000FF"}
" 292
" 293
" 84
" 85
" 6
" 7
" 124
" 84
" 292
" v:true
" 1foo
~~~

### 函数引用

### 列表

### 字典

## 语法

## 内部变量和函数

### 内部变量

变量名由字符、数字或下划线组成，且不能以数字开头。

旧版脚本使用`:let`命令创建变量，使用`:unlet`销毁变量。

使用未定义或已销毁的变量会报错（E121: Undefined variable: a）。

Vim9脚本中不再使用`let`而是使用`var`。

变量的作用域以及定义方式如下：

| 作用域 | 前缀 | 说明 |
|------:|:----:|:---|
| | (nothing) | 在函数中，作用域为整个函数；在旧版脚本中，为全局变量；在Vim9脚本中，作用域为整个脚本（类似于C的static）|
| buffer-variable | b: | 作用域为当前buffer |
| window-variable | w: | 作用域为当前窗口 |
| tabpage-variable | t: | 作用域为当前tab页 |
| global-variable | g: | 全局变量 |
| local-variable | l: | 作用域为函数内部，仅用于旧版函数 |
| script-variable | s: | 作用域为一个已经source的Vim脚本 |
| function-argument | a: | 函数参数，仅用于旧版脚本 |
| vim-variable | v: | 全局变量 | 

**作用域名自身也可以作为一个Dictionary被使用**，示例如下：

~~~vimrc
" 没有前缀，为全局变量，在不同script，window，tab可以使用
let a="Hello,world"
echo a

" 根据作用域名打印变量
let s:b="script variable b"
for k in keys(s:)
    echo s:[k]
endfor

let w:c="window variable c"
for k in keys(w:)
    echo w:[k]
endfor

let b:d="buffer variable d"
for k in keys(b:)
    echo b:[k]
endfor
~~~

输出结果如下：

~~~vim
Hello,world
script variable b
commandline
window variable c
...
~~~

#### buffer变量

以`b:`开头的变量的作用域是当前`buffer`。因此对于每个`buffer`都可以拥有一个同名变量。这种类型的变量会在`buffer`被清除或执行命令`bdelete`时被删除。

`b:changedtick`：`buffer`内置变量；表示当前`buffer`内容被修改次数；每次发生改变都会增加，包括`undo`；该变量常被用于在`buffer`发生变化时执行一些动作。

#### window变量

以`w:`开头的变量的作用域是当前窗口，当窗口关闭时变量自动被删除。

#### tabpage变量

以`t:`开头的变量的作用域是当前`tab`，当前标签页被关闭时变量会被删除。`vim`没有启用`+window`功能时不可用。

#### global变量

在函数内部或Vim9脚本中可以通过`g:`来使用全局变量。省略`g:`将会使用函数局部变量或脚本变量。

`g:`可以在任何地方使用。

#### local变量

在函数内部`local`变量可以直接使用，无需任何前缀。然而这可能会其他外部变量产生冲突，如果在使用时加上前缀`l:`就可以指定使用的是函数内部的变量，而非外部的。

例如，在已有`v:count`变量的前提下，在函数内部可以通过`l:count`定义一个新变量进行使用。

#### script变量

在旧版脚本中，`s:`开头的是`script`变量，该类型变量不能在当前`script`之外的地方使用。Vim9脚本中可以去掉`s:`，默认就是`script`变量。

相比`global`变量，使用`script`变量可以避免很多冲突。

分别在`script_var1.vim`和`script_var2.vim`中定义变量`s:counter`，验证之间不会相会影响：

~~~vim
"script_var1.vim
let s:counter = 0
function MyCounter()
    let s:counter = s:counter + 1
    echo s:counter
endfunction
command Tick call MyCounter()
"script_var2.vim
let s:counter="Hello,world"
Tick
echo s:counter
~~~

在`script_var1.vim`中定义命令`Tick`，在`script_var2.vim`中执行命令，执行结果如下：

~~~vim
1
Hello,world
Press ENTER or type command to continue
~~~

当相同的`script`被多次`source`时，使用的是相同的`script`变量。VIM运行过程中`script`变量一直有效。验证示例如下：

~~~vim
if !exists("s:counter")
    let s:counter=1
    echo "script executed for the first time"
else
    let s:counter = s:counter+1
    echo "script executed "..s:counter.." times now"
endif
~~~

多次使用`source`命令结果如下：

~~~vim
script executed for the first time
script executed 2 times now
...
~~~

#### VIM预定义的全局变量

| 变量名 | 变量说明 | 变量值类型 | 示例 |
|:------|:--------|:-----------:|:---|
| `v:arg` | Vim启动时携带的命令行参数 | list of strings | ['vim', 'predefined_var.vim'] |
| `v:exception` | 最近捕获的异常值 | string | "caught oops" |
| `v:throwpoint` | 最近捕获异常的位置 | string | "Exceptiohn from test.vim, line 2" |

### 内部函数

查看按函数用途分组的内部函数列表。

#### string函数

| 函数名 | 函数说明 |
|------:|:-----|
| `nr2char({expr} [, {utf8}])` | 根据参数值获取对应的ASCII字符 |
| `list2str({list} [, {utf8}])` | 根据number列表获取对应ASCII字符串 |
| `char2nr({string} [, {utf8}])` | 返回字符串第一个字符对应的ASCII码 |
| `str2list({string} [, {utf8}])` | 返回字符串每个字符对应的ASCII码（一个整数list） |
| `str2nr({string} [, {base} [, {quoted}]])` | 将string转换为为number，可以指定基数（2、8、10、16），会忽略对应基数的前缀， 数字之后的文本会被忽略 |
| `str2float({string} [, {quoted}])` | 将符合float格式的字符串转为float数值 |
| `printf({fmt}, {expr1} ...)` | 返回一个字符串 |
| `escape({string}, {chars})` | 用‘\’转义`string`中出现包含`chars`中的字符 |

## 函数定义

## 异常处理
