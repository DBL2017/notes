---
title: "LSP"
date: 2022-11-18T23:30:45+08:00
categories: [NVIM]
tags: [NVIM,LSP]
description:
draft: false
toc: true
hiddenFromHomePage: false
---

什么是LSP（Language Server Protocol）？

LSP如何工作？

neovim是怎么支持LSP的以及要如何配置LSP？

nvim-lspconfig，mason等插件的安装配置。
<!--more-->

## LSP

每个IDE都要为相关语言实现类似自动补全、转到定义、悬停单词查看文档、转到引用等功能。传统上，必须为每个IDE重复这项工作，因为每个IDE都提供不同的 API 来实现相同的功能。

**语言服务器**旨在提供特定于某种语言的智能分析，并且该服务器可以通过支持进程间通信的协议与IDE 进行通信。

**语言服务器协议 (LSP)** 的目标是标准化IDE和语言服务器通信的协议，因此单个语言服务器可以在多个IDE中重复使用，并且IDE也可以以最小的努力支持语言。

LSP是一个协议，不是具体的实现，它规定了语言服务器应当实现的一些规范条件。比如编码格式、数据结构（Text Documents，Position，Range，Location，……）、生命周期（Server lifetime）以及服务器可支持哪些语言特性（Language Features），如completion，hover，definition，codelens等等。

语言服务器可以使用任何语言编写，只需要支持进程间通信，并支持LSP即可。IDE只需要基于进程间通信的方式和语言服务器进行通信，并解析标准化格式[JSON-RPC](https://www.jsonrpc.org/specification)的json响应数据。

### 工作原理

语言服务器作为独立进程运行，同时与开发工具使用基于JSON-RPC的远程过程调用协议与服务器进行通信。

下面是一个开发工具在运行编辑期间和语言服务器通信的示例：![aaa](../LSP/language-server-sequence.png)

1. 用户在开发工具中打开文档：该工具会通知语言服务器文档已打开（`textDocument/didOpen`）。此时文件内容已被加载到开发工具的内存中，用于和语言服务器实时同步。
2. 用户编辑：该工具通知语言服务器文档更改（`textDocument/didChange`），程序语义信息由语言服务器更新。发生这种情况时，语言服务器会分析此信息，并通知开发工具（`textDocument/publishDiagnostics`）检测到的错误和警告。

### 交互方式

### 功能
