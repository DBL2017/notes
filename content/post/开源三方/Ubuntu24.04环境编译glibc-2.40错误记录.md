---
title: Ubuntu24.04环境编译glibc-2.40错误记录
date: 2024-10-26T12:47:51+08:00
categories:
  - 开源三方
tags:
  - GCC
  - GLibc
series: []
series_weight: 0
topics: [glibc, Linux, 源码编译, GCC, 编译问题]
description: Ubuntu24.04-x86_64 gcc-13.2.0 glibc-2.40编译错误记录，
draft: false
toc: false
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
本文记录了在`Ubuntu24.04-x86_64 gcc-13.2.0`环境下编译`glibc-2.40`出现的一系列错误以及解决方法。
<!--more-->

## 问题1

```makefile
wctomb.c:57:1: error: ‘artificial’ attribute ignored [-Werror=attributes]
   57 | libc_hidden_def (wctomb)
```

### 解决方法

增加`CFLAGS`参数：`../configure CFLAGS="-U_FORTIFY_SOURCE"`

### 相关引用

[Build fail on Ubuntu 24.04 (sourceware.org)](https://sourceware.org/pipermail/libc-alpha/2024-September/159662.html)

## 问题2

```makefile
In file included from <command-line>:
./../include/libc-symbols.h:75:3: error: #error "glibc cannot be compiled without optimization"
   75 | # error "glibc cannot be compiled without optimization"
      |   ^~~~~
In file included from <command-line>:
./../include/libc-symbols.h:75:3: error: #error "glibc cannot be compiled without optimization"
   75 | # error "glibc cannot be compiled without optimization"
      |   ^~~~~
In file included from <command-line>:
./../include/libc-symbols.h:75:3: error: #error "glibc cannot be compiled without optimization"
   75 | # error "glibc cannot be compiled without optimization"
      |   ^~~~~
In file included from <command-line>:
./../include/libc-symbols.h:75:3: error: #error "glibc cannot be compiled without optimization"
   75 | # error "glibc cannot be compiled without optimization"
      |   ^~~~~
In file included from <command-line>:
./../include/libc-symbols.h:75:3: error: #error "glibc cannot be compiled without optimization"
   75 | # error "glibc cannot be compiled without optimization"
      |   ^~~~~
In file included from <command-line>:
./../include/libc-symbols.h:75:3: error: #error "glibc cannot be compiled without optimization"
   75 | # error "glibc cannot be compiled without optimization"
      |   ^~~~~
make[2]: *** [../o-iterator.mk:9: /home/blduan/projects/open_source/glibc-2.40/build/stdlib/inlines.os] Error 1
make[2]: *** Waiting for unfinished jobs....
make[2]: *** [../o-iterator.mk:9: /home/blduan/projects/open_source/glibc-2.40/build/stdlib/divrem.os] Error 1
make[2]: *** [../o-iterator.mk:9: /home/blduan/projects/open_source/glibc-2.40/build/stdlib/mul.os] Error 1
make[2]: *** [../o-iterator.mk:9: /home/blduan/projects/open_source/glibc-2.40/build/stdlib/divmod_1.os] Error 1
make[2]: *** [../o-iterator.mk:9: /home/blduan/projects/open_source/glibc-2.40/build/stdlib/mod_1.os] Error 1
make[2]: *** [../o-iterator.mk:9: /home/blduan/projects/open_source/glibc-2.40/build/stdlib/wctomb.os] Error 1
make[2]: Leaving directory '/home/blduan/projects/open_source/glibc-2.40/stdlib'
make[1]: *** [Makefile:484: stdlib/subdir_lib] Error 2
make[1]: Leaving directory '/home/blduan/projects/open_source/glibc-2.40'
make: *** [Makefile:9: all] Error 2
```

### 解决方法

`../configure CFLAGS="-U_FORTIFY_SOURCE -O2"`