---
title: Ubuntu24.04 apt upgrade提示esm-apps
date: 2024-12-17T22:32:01+08:00
categories:
  - 问题排查
tags:
  - Ubuntu24
  - Ubuntu
  - esm-apps
series:
  - 问题列表
series_weight: 0
topics: [Ubuntu, APT, ESM Apps, 软件包管理, 系统配置]
description: 
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
记录一下Ubuntu24.04上进行`apt upgrade`时提示信息包含`esm-apps`的问题，然后通过移除`20apt-esm-hook.conf`去掉该提示信息。
<!--more-->

## 问题

`sudo apt upgrade`结果中会出现以下信息：

```ini
Get more security updates through Ubuntu Pro with 'esm-apps' enabled:

  libcjson1 libpostproc57 libavcodec60 libavutil58 libswscale7 libswresample4

  libavformat60 libavfilter9

Learn more about Ubuntu Pro at https://ubuntu.com/pro
```

## 解决方法

移除`/etc/apt/apt.conf.d`目录下的`20apt-esm-hook.conf`。  

```bash
blduan@ubuntu24:/etc/apt/apt.conf.d$ ls
01-vendor-ubuntu  01autoremove  20apt-esm-hook.conf  20auto-upgrades  20packagekit  50appstream  50command-not-found  50unattended-upgrades  70debconf  99needrestart

```