---
title: TCP之MSS字段备注
date: 2025-05-12T15:11:48+08:00
categories:
  - 传输协议
tags:
  - 传输协议
  - TCP
  - MSS
series:
  - TCP
series_weight: 0
topics: [TCP, MSS, MTU, IP分片, 隧道网络]
description: 调整TCP参数MSS字段，来设置在TCP层分片而非IP层。当TCP负载大小不超过TCP的MSS字段值但其加上TCP头、IP头之后超过链路层MTU时，就会触发IP层分片。正常TCP的MSS字段值为MTU-IPv4头-TCP头=1500-20-20=1460字节或MTU-IPv6头-TCP头=1500-40-20=1440字节。当时当遇到IPIP协议（例如IPv4 over IPv6），此时TCP的MSS字段如果仍旧为1460或1440字节时，就会触发IP层分片，此时应设置为MTU-IPv6头-IPv4头-TCP头=1500-40-20-20=1420字节。
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
调整TCP参数MSS字段，来设置在TCP层分片而非IP层。

当TCP负载大小不超过TCP的MSS字段值但其加上TCP头、IP头之后超过链路层MTU时，就会触发IP层分片。

正常TCP的MSS字段值为MTU-IPv4头-TCP头=1500-20-20=1460字节或MTU-IPv6头-TCP头=1500-40-20=1440字节。

当遇到IPIP协议（例如IPv4 over IPv6），此时TCP的MSS字段如果仍旧为1460或1440字节时，就会触发IP层分片（TCP层为查过MSS字段值不会触发分片，IP层超过1500字节触发分片），此时应设置为MTU-IPv6头-IPv4头-TCP头=1500-40-20-20=1420字节。
<!--more-->

## 如何设置TCP参数使数据包在TCP层分片而非IP层

要实现TCP层分片而非IP层分片，核心在于**调整TCP参数控制MSS（Maximum Segment Size，最大报文段大小），使其不超过路径MTU（Maximum Transimission Unit，最大传输单元）的限制**。

### MSS与MTU的关系

1. **MTU**：链路层允许的最大数据包大小（例如以太网默认为1500字节）。
2. **MSS**：TCP层单次可传输的最大数据载荷，计算公式为**MSS=MTU-IP头（20字节或40字节）-TCP头（20字节）**。例如，若MTU为1500字节，则MSS为1460字节（IPv4）或1440字节（IPv6）。

通过TCP分段确保每个报文段（含IP头）不超过MTU，从而避免IP层分片。

### TCP参数MSS设置方法

手动设置MSS：在三次握手时协商MSS值。例如，在Linux系统中可通过以下命令修改MSS：

```sh
iptables -A OUTPUT -p tcp --tcp-flags SYN,RST SYN -j TCPMSS --set-mss 1460
```

此命令在SYN报文发送时强制设置MSS为1460字节，以确保后续数据分段。

动态适应路径MTU：启用路径MTU发现（PMTUD），让TCP自动调整MSS。在Linux中开启：

```sh
sysctl -w net.ipv4.tcp_mtu_probing=2 # 0关闭，1按需启用，2始终启用
```

当路径中存在更小MTU时，TCP会根据ICMP反馈动态降低MSS。




