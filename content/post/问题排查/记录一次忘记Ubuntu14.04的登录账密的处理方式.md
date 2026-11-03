---
title: 记录一次忘记Ubuntu14.04的登录账密的处理方式
date: 2025-08-18T11:56:59+08:00
categories:
  - 问题排查
tags:
  - Ubuntu
  - 忘记密码
  - GRUB
  - Advanced Mode
series:
  - 问题列表
series_weight: 0
topics: [Ubuntu, GRUB, Recovery Mode, 密码重置, 虚拟机]
description: 本文主要记录如何通过GRUB中的Ubuntu Advanced中的recovery mode来重置密码。
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
有一个至少半年都没使用过的基于Ubuntu14.04的虚拟机编译环境，在最近使用时尝试了所有可能的账密之后均无法登录。

本文主要记录如何通过Ubuntu Advanced中的recovery mode来重置密码。
<!--more-->
## 密码重置

1. VMWare虚拟机重启时长按Shift键进入到GRUB配置界面。![](选择Ubuntu高级选项.png)
2. 进入“Ubuntu 高级选项”的“recovery mode”模式。![](选择恢复模式.png)
3. 选择“root”，并回车，注意可能显示不全需要右侧滚动条下滑到最底部。![](root提示符.png)
4. 以写权限重新挂载根目录：`mount -rw -o remount /`。
5. `passwd`命令重置密码：![](重置密码.png)
6. exit并返回菜单，启用正常模式。

![](resume模式启用.png)

## tty可以登录但界面不行

原因是`cranyon`用户连接X11服务器的权限不够，使用`sudo chown cranyon ~/.Xauthority`增加权限即可。

![](Xauthority权限设置.png)