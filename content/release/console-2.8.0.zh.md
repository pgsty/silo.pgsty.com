---
title: "Console 2.8.0 · 对象下载与 API 配置保存"
linkTitle: "Console 2.8.0"
date: 2026-12-06T00:00:00+08:00
author: "SILO"
description: "Console 2.8.0 改善长对象名的显示，修正 Windows 深层目录下的版本下载，并在保存 API 配置时保留其他设置。"
tags: [Release, Console]
weight: 1
url: "/zh/release/console-2.8.0/"
aliases: [/blog/release/console-2.8.0/]
---

Console 2.8.0 改善长对象名的显示，修正 Windows 深层目录下的版本下载，并在保存 API 配置时保留其他设置。 源码版本为 `v2.8.0`。

[源码标签](https://github.com/pgsty/silo-console/tree/v2.8.0) · [4d0ca60d3c24](https://github.com/pgsty/silo-console/commit/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34) · [构建与验证](https://github.com/pgsty/silo-console/actions/runs/47524020790) · [GitHub Releases](https://github.com/pgsty/silo-console/releases)

## 控制台变化

桌面端和移动端的对象详情标题现在能容纳较长文件名，鼠标悬停可查看全名。在 Windows 上，从深层前缀下载时会使用选中的对象和版本，并采用重命名对话框中填写的文件名。[问题 #367](https://github.com/pgsty/silo/issues/367)

保存 API 配置时只提交用户修改过且服务端支持的字段，保留原有 CORS 允许列表和环境变量覆盖值。在窄屏上，LDAP 和 OpenID 字段与提示标识保持对齐，键盘也能访问提示。

## 内嵌与独立版本

内嵌前端使用 Node 24.22.1、Yarn 4.13.0 和锁文件重建，包含 DOMPurify 3.5.1。独立 Console 采用 mcli 20261206 对应的源码提交和 silo-pkg v3.17.0。本次 SILO 服务端内嵌同一提交的 Console。[mcli 发版说明](/zh/release/mcli-20261206/) · [服务端发版说明](/zh/release/silo-20261206/)

双架构镜像 `docker.io/pgsty/silo-console:v2.8.0` 的索引摘要为 `sha256:1aec74ac97b8c5f6b574fefc93c4427ef985b2ad388745e401943d57f3d16205`。
