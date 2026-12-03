# ZeroTier One for fnOS

[中文说明](README.md) | English

![Version](https://img.shields.io/badge/version-2.0.4-blue)
![Platform](https://img.shields.io/badge/platform-fnOS%20%2F%20x86__64-orange)
![License](https://img.shields.io/badge/license-MIT%20%2F%20BSL--1.1-green)
![Gateway](https://img.shields.io/badge/gateway-unified-success)

A native ZeroTier One client for feiniu fnOS, with a visual web management UI for secure remote LAN access.

## ✨ Features

- **Unified Gateway**: Reuses the fnOS login session. No extra public Web port is required.
- **Visual Network Management**: View service status and virtual IPs, and join a network with a 16-digit Network ID.
- **Access Control**: Status viewing requires login; joining or leaving networks is restricted to administrators.
- **Live Feedback**: Breathing status indicators and connection animations keep you informed.
- **Shared Core**: Uses the ZeroTier One network core for interoperability with official clients.

## 📸 Screenshots

### Home

Enter a Network ID to join a ZeroTier network.

![Home](screenshots/screenshot1.png)

### Connected

Get immediate feedback after joining a network.

![Connected](screenshots/screenshot2.png)

### Network Status

View joined networks, authorization status, and virtual IP addresses.

![Network Status](screenshots/screenshot3.png)

## 📦 Installation

1. Download the latest `zerotierone-*.fpk` package from [Releases](https://github.com/gantaogantao/ZeroTierOne-fnOS/releases).
2. In fnOS, open **App Management → Manual Install** and select the FPK file.
3. Once installed, find **ZeroTier One** in your app list and open it.

## 🚀 Getting Started

1. Visit [ZeroTier Central](https://my.zerotier.com/) and create a network.
2. Install and open this app, enter the 16-digit Network ID in the management UI, and click Connect.
3. Authorize the new node in ZeroTier Central.
4. Wait for the node to come online, then view its virtual IP and communicate with other nodes.

> New nodes appear in ZeroTier Central's pending authorization list after connecting. Authorize them to enable communication.

## 🔒 Security & Permissions

- No public Web port is exposed; access is available only through the fnOS unified gateway.
- Status viewing requires login; joining or leaving networks is restricted to administrators.

## 💻 Compatibility

| Item | Requirement |
| --- | --- |
| System | fnOS ≥ 1.1.3100 |
| Architecture | x86_64 |
| Network | Access to ZeroTier root servers and peer nodes |

## 📄 License

- fnOS integration: [MIT](LICENSE)
- ZeroTier core: [BSL-1.1](LICENSE-ZeroTier)

The upstream core is developed by [ZeroTier, LLC](https://github.com/zerotier/ZeroTierOne). This project provides fnOS integration and a management UI.
