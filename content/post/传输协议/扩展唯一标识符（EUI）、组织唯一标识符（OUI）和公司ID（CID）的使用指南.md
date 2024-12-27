---
title: 扩展唯一标识符（EUI）、组织唯一标识符（OUI）和公司ID（CID）的使用指南
date: 2024-12-27T09:59:42+08:00
categories:
  - 传输协议
tags:
  - 传输协议
  - IPv6
  - EUI
  - OUI
  - CID
  - EUI64
series:
  - 传输协议
series_weight: 0
description: 
draft: true
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
本教程涵盖了由IEEE注册机构（IEEE RA）分配的**组织标识符**以及基于它们的**扩展标识符**。它涵盖了与受让人和标准开发人员相关的标识符格式、分配、指导方针和政策。本教程包括与组织标识符（如组织唯一标识符（OUI）和公司ID（CID））和扩展标识符（如扩展唯一标识符（EUI）和扩展本地标识符（ELI））相关的信息。
<!--more-->

## 目录

1. [IEEE管理的组织标识符：OUI和CID](#IEEE管理的组织标识符：OUI和CID)
2. [OUI](#OUI)

## IEEE管理的组织标识符：OUI和CID

IEEE注册机构（IEEE Registration Authority, IEEE RA）为组织分配全球唯一标识符。分别是24位组织唯一标识符（Organizationally Unique Identifier, OUI）和24位公司ID（Company ID, CID），这两种标识符彼此相关，除了X位用来区分，其余位完全相同。每个分配的OUI和CID都是唯一的。

| X 位 | 标识符 |
| :-: | :-: |
|  0  | OUI |
|  1  | CID |

OUI或CID可用于识别公司、组织、实体、制造商、供应商等。

IEEE注册机构还识别并分配36位**OUI-36**作为组织的全球唯一标识符。分配的**OUI-36**的前24位不与任何已分配的OUI或CID重复。

## OUI

OUI是一个24位（三个字节）序列。字节0是初始（最重要）字节。字节0的最低有效位和第二最低有效位分别被指定为M位和X位。在OUI中，M和X位都具有值0。

## 引用文档

[Guidelines for Use of Extended Unique Identifier (EUI), Organizationally Unique Identifier (OUI), and Company ID (CID) – IEEE](https://standards-support.ieee.org/hc/en-us/articles/4888705676564-Guidelines-for-Use-of-Extended-Unique-Identifier-EUI-Organizationally-Unique-Identifier-OUI-and-Company-ID-CID)