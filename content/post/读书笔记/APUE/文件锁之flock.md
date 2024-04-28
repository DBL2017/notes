---
title: 文件锁之flock
date: 2024-04-18T23:35:29+08:00
categories:
  - 读书笔记
tags:
  - APUE
  - 文件锁
  - 记录锁
  - 建议性锁
  - 强制性锁
  - flock
series:
  - APUE
series_weight: 1402
description: 
draft: true
toc: true
mathjax: false
hiddenFromHomePage: false
---
文件锁的作用：当第一个进程正在读或修改文件的某个部分时，使用文件锁可以阻止其他进程修改文件的相同部分。

因此文件锁可用于多个进程之间进行同步，防止进程间的竞争状态。

Linux系统支持两组给文件加锁的不同API，分别是`fcntl`与`flock`。本节主要记录`flock`的实现原理以及使用方式。
<!--more-->


