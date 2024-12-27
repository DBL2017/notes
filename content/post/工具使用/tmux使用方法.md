---
title: tmux使用方法
date: 2024-12-17T22:44:11+08:00
categories:
  - 工具使用
tags: 
  - tmux
  - session
series: []
series_weight: 0
description: tmux是一种终端多路复用器：它可以在一个屏幕上创建、访问和控制多个终端。本文目前主要记录了一些tmux使用的快捷键和配置
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
tmux是一种终端多路复用器：它可以在一个屏幕上创建、访问和控制多个终端。

启动tmux时，它会创建一个带有单一窗口的新会话并显示在屏幕上。 屏幕底部的状态行显示当前会话的信息，并用于输入交互式命令。

本文目前主要记录了一些tmux使用的快捷键。

持续更新中🛵🛵🛵
<!--more-->

## session

新建会话：`tmux new -s <session-nmae>`

查看会话：`tmux ls`

进入已有会话：`tmux attach -t <session-name>`

切换会话：`tmux switch -t <session-name>`

退出会话但不关闭session：`tmux detach`

关闭会话：`exit`

## window

新建窗口：`ctrl+b` `c`

删除窗口：`ctrl+b` `x`

切换到下一个窗口：`ctrl+b` `n`

切换到上一个窗口：`ctrl+b` `p`

选择会话选择窗口：`ctrl+b` `w`
## pane

左右分屏：`ctrl+b` `%`

上下分屏：`ctrl+b` `"`

分屏跳转：`ctrl+b` <方向键>

关闭当前pane：`ctrl+b` `x`

和下一窗格交换位置：`ctrl+b` `}`

和上一窗格交换位置：`ctrl+b` `{`

将当前pane转为单独的window：`ctrl+b` `!`

### 分屏时保持上一个pane的工作目录

在`~/.tmux.conf`中添加下面两行：

```init
# 设置新的pane在当前目录中打开
bind % split-window -h -c "#{pane_current_path}"
bind '"' split-window -v -c "#{pane_current_path}"
```

## tmux.conf

```init
setw -g mode-keys vi

set-option -g base-index 1 # 窗口的初始序号：默认为0
set-option -g display-time 5000
set-option -g repeat-time 1000
set-option -g status-keys vi

# panes
set-option -g pane-base-index 1
set -g pane-border-style 'fg=red'
set -g pane-active-border-style 'fg=yellow'

# 设置新的pane在当前目录中打开
bind % split-window -h -c "#{pane_current_path}"
bind '"' split-window -v -c "#{pane_current_path}"

# | 垂直分割
bind-key | split-window -h
# - 水平分割
bind-key - split-window -v

# statusbar
set -g status-position bottom
set -g status-justify right
set -g status-style 'fg=red'

set -g status-left '#S'
set -g status-left-length 10

set -g status-right-style 'fg=black bg=yellow'
set -g status-right ''
set -g status-right-length 100

setw -g window-status-current-style 'fg=black bg=green'
setw -g window-status-current-format ' #I #W #F '

setw -g window-status-style 'fg=red bg=black'
setw -g window-status-format ' #I #[fg=white]#W #[fg=yellow]#F '

setw -g window-status-bell-style 'fg=yellow bg=red bold'

# 粘贴复制
bind -T copy-mode-vi v send-keys -X begin-selection
bind -T copy-mode-vi y send-keys -X copy-pipe-and-cancel "xclip -selection clipboard -i"
```