# ZeroTier One for fnOS

[English README](README-en.md) | 中文说明

![Version](https://img.shields.io/badge/version-2.0.4-blue)
![Platform](https://img.shields.io/badge/platform-fnOS%20%2F%20x86__64-orange)
![License](https://img.shields.io/badge/license-MIT%20%2F%20BSL--1.1-green)
![Gateway](https://img.shields.io/badge/gateway-unified-success)

ZeroTier One 的飞牛 fnOS 原生客户端，集成可视化 Web 管理界面，让你随时远程接入家中局域网。

## ✨ 功能特点

- **统一网关访问**：复用 fnOS 登录态，无需开放独立 Web 端口。
- **可视化网络管理**：实时查看服务状态、虚拟 IP，支持通过 16 位 Network ID 快速加入网络。
- **安全鉴权**：状态查看需登录，加入 / 退出网络限管理员操作。
- **灵动交互**：呼吸灯状态反馈与连接成功动效，运行状态一目了然。
- **同核互联**：沿用 ZeroTier One 网络核心，与官方客户端互联互通。

## 📸 界面预览

### 主界面

输入 Network ID 即可加入 ZeroTier 网络。

![主界面](screenshots/screenshot1.png)

### 连接成功

加入网络后即时反馈连接状态。

![连接成功](screenshots/screenshot2.png)

### 网络状态

查看已加入网络、授权状态与虚拟 IP。

![网络状态](screenshots/screenshot3.png)

## 📦 安装

1. 前往 [Releases](https://github.com/gantaogantao/ZeroTierOne-fnOS/releases) 下载最新的 `zerotierone-*.fpk` 安装包。
2. 在 fnOS 中打开 **应用管理 → 手动安装**，选择下载的 FPK 文件。
3. 安装完成后，在应用列表中找到 **ZeroTier One** 并打开。

## 🚀 使用

1. 前往 [ZeroTier Central](https://my.zerotier.com/) 注册并创建一个网络。
2. 安装并打开本应用，将 16 位 Network ID 输入管理界面并点击连接。
3. 在 ZeroTier Central 中授权新节点。
4. 等待节点上线，即可查看虚拟 IP 并与其他节点通信。

> 新节点连接后会出现在 ZeroTier Central 的待授权列表中，授权后即可通信。

## 🔒 安全与权限

- 不暴露公网 Web 端口，仅通过 fnOS 统一网关访问。
- 状态查看需登录，加入 / 退出网络限管理员操作。

## 💻 兼容性

| 项目 | 要求 |
| --- | --- |
| 系统 | fnOS ≥ 1.1.3100 |
| 架构 | x86_64 |
| 网络 | 可访问 ZeroTier 根服务器与对端节点 |

## 📄 许可证

- fnOS 适配层：[MIT](LICENSE)
- ZeroTier 网络核心：[BSL-1.1](LICENSE-ZeroTier)

上游核心由 [ZeroTier, LLC](https://github.com/zerotier/ZeroTierOne) 开发，本项目仅做 fnOS 平台适配与界面封装。
