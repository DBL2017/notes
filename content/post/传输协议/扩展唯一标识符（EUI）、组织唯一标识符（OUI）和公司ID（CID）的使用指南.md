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
mathjax: true
hiddenFromHomePage: false
stickyHomePage: false
---
本教程涵盖了由IEEE注册机构（IEEE RA）分配的**组织标识符**以及基于它们的**扩展标识符**。

它涵盖了与受让人和标准开发人员相关的标识符格式、分配、指导方针和政策。

本教程包括与组织标识符（如组织唯一标识符（OUI）和公司ID（CID））和扩展标识符（如扩展唯一标识符（EUI）和扩展本地标识符（ELI））相关的信息。
<!--more-->
## IEEE管理的组织标识符：OUI和CID

IEEE注册机构（IEEE Registration Authority, IEEE RA）为组织分配全球唯一标识符。分别是24位**组织唯一标识符**（Organizationally Unique Identifier, OUI）和24位**公司ID**（Company ID, CID），这两种标识符彼此相关，除了X位用来区分，其余位完全相同。每个分配的OUI和CID都是唯一的。

| X 位 | 标识符 |
| :-: | :-: |
|  0  | OUI |
|  1  | CID |

OUI或CID可用于识别公司、组织、实体、制造商、供应商等。

IEEE注册机构还识别并分配36位**OUI-36**作为组织的全球唯一标识符。分配的**OUI-36**的前24位不与任何已分配的OUI或CID重复。

## 组织唯一标识符 Organizationally Unique Identifier

OUI是一个24位（三个字节）序列。字节0是初始（最重要）字节。字节0的最低有效位和第二最低有效位分别被指定为M位和X位。在OUI中，M和X位都具有值0。

分配给早期以太网实施者的大约18个组织标识符（在IEEE Std 802.3-1985批准之前进行的一些BlockID分配）的X位等于1。BlockID与取代它的OUI相同，也是24位，用来作为 $2^{24}$ 个48位MAC地址块的基础。BlockID的分配记录在MA-L（OUI）注册表中。

![OUI结构图](OUI结构图.svg)

OUI能够用6个十六进制数的格式来表示。或者以“-”连接的16进制的字节表示，IEEE RA将使用这种方法作为OUI的十六进制表示。

下表展示了基于十六进制数格式`ACDE48`和16进制的字节表示`AC-DE-48`：

![OUI结构图示例图](OUI结构图示例图.svg)

## OUI36

OUI-36是36位（4.5个字节）序列。与OUI相同的是，字节0仍然是最重要的，同时最低有效位和第二最低有效位分别被指定为M位和X位。同时在OUI-36中，M和X位均为0。

在需要36位组织标识符或36位协议标识符的情况下，可以使用OUI-36分配。例如，一些协议指定36位标识符来标识组织或该组织指定的对象。OUI的受让人可以通过在OUT尾部添加12位来创建OUI-36。如果OUI-36的受让人需要一个唯一的24位组织标识符，建议进行CID分配。

OUI-36可以表示为9个十六进制数字的16进制数。或者，它可以使用IEEE RA十六进制（十六进制）表示法表示为由“-”分隔的字节。下表显示了OUI-36的一个示例，其十六进制形式为“ACDE48234”，十六进制表示为“AC-DE-48-23-4”。

![OUI-36示例图](OUI-36示例图.svg)

IEEE RA通过将12位拼接到24位IEEE保留的基本OUI来创建OUI-36，将这12位连接在字节2的最低有效位之后。基本OUI不会被分配给其他组织，也不会被用作OUI。OUI36的受让人不得截断OUI-36用作OUI，因为IEEE RA将使用基本OUI将OUI-36值分配给多个组织。

不应就基本OUI做出任何推定。例如，不应假定分配给单个组织的多个OUI-36任务将共享一个共同的基本OUI。

## 公司ID Company ID

CID是一个24位（三字节）序列。CID的结构如下图所示。字节0是初始（最重要）字节。字节0的四个最低有效位分别指定为**M位、X位、Y位和Z位**。在CID中，M、X、Y、Z位分别具有值0、1、0和1。

![CID结构图](CID结构图.svg)

CID可以表示为6个16进制数。或者，它可以用IEEE RA十六进制（十六进制）表示法中由“-”分隔的字节表示。下表显示了一个CID示例，其形式为16进制“AADE48”，十六进制表示为“AA-DE-48”

![CID示例图](CID示例图.svg)

## 扩展标识符 Extended Identifiers

除了用作全球唯一的组织标识符外，OUI、OUI36或CID还可以**通过连接额外的区分位**用作扩展标识符的基础，包括协议标识符和上下文相关标识符。这些扩展标识符可能是**全局唯一**的（例如EUI-48和EUI-64），也可能仅在使用它们的**上下文中是唯一**的。详情如下。

## 扩展唯一标识符 Extended Unique Identifiers

扩展唯一标识符(EUI)可以是48位（EUI-48）或64位（EUI-64）。

**除了一些关于协议标识符的例外，每个EUI都应该是全局唯一的，并且绑定到需要唯一标识的硬件设备实例或其他对象**。

根据各种标准的规定，EUI-48和EUI-64标识符最常用作全局唯一网络地址(有时称为MAC地址)。例如，根据IEEE标准802，EUI48通常用作硬件接口的地址，历史上使用的名称是“MAC-48”。根据IEEE标准1588， EUI64可以用作时钟的标识符。根据IEEE标准802规定64位的全局唯一网络地址使用EUI64。

**当EUI被被用作MAC地址时（例如，IEEE802网络地址），字节0的两个最低有效位具有特殊作用。字节0的最低有效位（I/G位）表示单播地址（I/G=0）或组播地址（I/G=1）。字节0的第2最低有效位（U/L位）表示地址是全局（U/L=0）或本地（U/L=1）管理。全局管理的地址是全局唯一的**。

通过扩展OUI创建的EUI，OUI是开始的3个字节。通过扩展OUI-36创建的EUI，OUI-36是开始的4.5个字节。

由于IEEE RA分配的OUI和OUI-36的X位为0，因此从该OUI和OUI-36扩展创建的EUI具有U/L位为0，当用作MAC地址时表示为一个全局地址。

同理，IEEE RA分配的OUI和OUI-36的M位为0，因此从该OUI和OUI-36进行扩展创建的EUI具有I/G位为0，当用作MAC地址时表示为单播地址。

OUI或OUI-36的受让人被独家授权，允许修改所分配的OUI或OUI-36的M位为1，并通过扩展经过修改的OUI或OUI-36来分配I/G位为1的组MAC地址。但是这些地址不是EUI并且不能全局标识硬件，即使U/L位为0（这是因为IEEE RA分配的OUI已经指定M位为0，修改之后不属于OUI，因此也不属于EUI）。

## 扩展本地标识符 Extended Local Identifier （ELI）

扩展本地标识符（ELI）是通过扩展CID创建的，CID作为开始的3个字节。ELI-48指的是48位的ELI，ELI-64则指的是64位ELI。

由于IEEE RA分配的CID的X位为1，因此通过扩展CID创建的ELI的U/L位为1因此当被用作MAC地址时为本地地址。本地地址不是全局唯一的，网络管理员仅需要确保本地地址在路由器之内的唯一性（ELI可以被用作本地MAC地址，也可以做其他用途）。

IEEE标准802规定了结构化本地地址计划（Structure Local Address Plan, SLAP），该计划描述了在基于CID的Y和Z位划分的本地MAC地址空间的一个象限中的ELI使用方法。在本地MAC地址空间的其他象限中，SLAP描述了不基于CID的标准分配标识符（Standard Assigned Identifiers, SAIs）和管理分配标识符（Administratively Assigned Identifiers AAIs）的使用（这段话的含义是基于CID扩展生成的本地MAC地址占据了本地MAC地址空间的一个象限，而本地MAC地址空间具有4个象限，其他本地MAC地址空间象限和CID无关，在这些象限中可以使用SAI和AAI等和CID无关的方式分配本地MAC地址）。

由于IEEE RA分配的所有CID的M位为0，因此从分配的CID扩展而来的ELI的I/G位为0，因此ELI被用作MAC地址时为单播地址。

CID的受让人可以通过修改CID的M位为1，然后进行扩展，来分配本地组MAC地址。扩展之后的标识符仍属于ELI（这是因为IEEE RA分配CID时并没有指定M位必须为0）。

## IEEE RA的标识符分配

一个分配的EUI（扩展唯一标识符）块可以被视为从一个基础编号（例如OUI，组织唯一标识符）通过连接一个扩展标识符而形成的数字序列。它也可以被描述为一个连续的EUI-48或EUI-64范围。

IEEE RA以三种不同的大小分配EUI块。
1. MA-L分配块提供 $2^{24}$ 个EUI-48标识符和 $2^{40}$ 个EUI-64标识符。
2. MA-M分配块提供 $2^{20}$ 个EUI-48标识符和 $2^{36}$ 个EUI-64标识符。
3. MA-S分配块提供 $2^{12}$ 个EUI-48标识符和 $2^{28}$ 个EUI-64标识符。

MA-L分配包括OUI的分配，OUI是分配的EUI-48和EUI-64扩展标识符块的基础。MA-L相当于2014年1月1日之前进行的OUI分配，其中还包括OUI和相关EUI-48和EUI-64标识符块的分配。

MA-S分配包括OUI-36的分配，OUI-36是分配的EUI-48和EUI-64扩展标识符块的基础。MA-S不包括24位OUI的分配。MA-S块的前24位是一个已经被IEEE RA分配了的OUI。
## EUI结构和表示

下表说明EUI-48的结构及其与IEEE RA分配的关系。


## 引用文档

[Guidelines for Use of Extended Unique Identifier (EUI), Organizationally Unique Identifier (OUI), and Company ID (CID) – IEEE](https://standards-support.ieee.org/hc/en-us/articles/4888705676564-Guidelines-for-Use-of-Extended-Unique-Identifier-EUI-Organizationally-Unique-Identifier-OUI-and-Company-ID-CID)
