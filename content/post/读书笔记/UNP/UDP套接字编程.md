---
title: UDP套接字编程
date: 2026-10-01T21:53:56+08:00
categories:
  - 读书笔记
tags:
  - 套接字编程
series: [UNP]
series_weight: 8000
description:
draft: true
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---


<!--more-->
## 概述

和TCP相比，UDP是无连接不可靠的数据包协议。

客户端不与服务器建立连接，而是只管使用`sendto`函数给服务器发送数据包，其中必须指定服务器地址作为参数。同样服务器不接受来自客户端的连接，而是只管调用`recvfrom`函数，等待来自某个客户端的数据到达。`recvfrom`函数会返回接收到的数据包与客户端的协议地址，因此服务器可以把响应发送给对应的客户端。

![UDP客户端与服务器所用的套接字函数](UDP客户端与服务器所用的套接字函数.svg)

## `recvfrom`和`sendto`函数

```c
#include <sys/socket.h>

ssize_t recvfrom(int sockfd, void buf[len], size_t len, int flags,
                 struct sockaddr *src_addr,
                 socklen_t *addrlen);
ssize_t sendto(int sockfd, const void buf[len], size_t len, int flags,
               const struct sockaddr *dest_addr, socklen_t addrlen);
               
// 成功返回读或写的字节数，出错返回-1
```

前3个参数`sockfd`、`buf`和`len`等同于`read`和`write`函数的参数：描述符、读入或写出缓冲区的指针和读写字节数。

`flags`参数用于控制发送和接收的行为。

`sendto`函数的`dest_addr`参数指向**数据报接收者的协议地址对应的套接字地址结构**，大小由`addrlen`参数指定。

`recvfrom`函数的`src_addr`参数指向**数据报发送者的协议地址对应的套接字地址结构**，`addrlen`参数存放`src_addr`中填写的字节数，这两个参数均由`recvfrom`函数返回时填充。

`recvfrom`函数的最后两个参数类似于`accept`的最后两个参数：返回时其中套接字地址结构的内容用来指示谁发送了数据报。`sendto`函数的最后两个参数类似于`connect`的最后两个参数：调用时其中套接字地址结构填充数据报即将发往的协议地址。

两个函数的返回值是读/写数据的长度。

写一个长度为0的数据报是可行的。在UDP的情况下，会形成一个只包含一个IP首部（IPv4为20字节，IPv6为40字节）和一个8字节UDP首部而没有数据的IP数据报。这意味着对于UDP协议，`recvfrom`函数返回0值是可接受的（不像TCP套接字上`read`返回0值表示对端已关闭连接）。

如果`recvfrom`函数的`src_addr`是空指针，那么相应的存放长度的参数`addrlen`也必须为空指针，表明接收者不关心发送者的协议地址。



