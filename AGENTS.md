# AGENTS.md — ZeroTierOne-fnOS 正式项目

> 立项：2026-12-03
> 最后核对：2026-12-03（依据飞牛开发者文档 FAQ / Manifest / 权限 / 依赖 / 统一网关原文）
> 详细经过见 `开发纪要/立项与决策纪要.md`，原始对话见 `开发纪要/会话原始记录-2026-12-02~03.jsonl`

---

## 项目定位

把 ZeroTier One（上游核心作者 ZeroTier）适配为飞牛 fnOS 原生应用，在应用中心一键安装，通过统一网关提供 Web 管理台。

- 应用包名：`zerotierone`（后台“包名”、manifest.appname、安装目录 `/var/apps/zerotierone`、入口 ID `zerotierone.Application` 必须一致）
- `maintainer = ZeroTier`（上游核心开发者）；`distributor = 梳油头的小男孩`（fnOS 适配与发布者）——这是正确分工，不要改
- 正式根目录：`/Users/zeng/Desktop/00.App开发/ZeroTierOne-fnOS`
- 远程：`git@github.com:gantaogantao/ZeroTierOne-fnOS.git`（HTTPS 无凭据，必须用 SSH）

---

## 铁律

1. **先查文档，再改代码。** 依据在 `开发纪要/` 的官方文档快照（`/llms-full.txt`）；查不到就写“待真机确认”，不假设接口或依赖存在。文档原话：“不要假设未公开的接口可用；缺少信息时请指出需要确认的内容。”
2. **真机验证通过前不 push、不打 tag、不发 Release。**
3. **私钥 `developer.key` 只在 `~/fnos-cert/`，权限 600，永不进项目、git、FPK。** 项目里只放 CSR 和已签发 CRT。
4. **每次改 manifest 必须 bump version**，打包前清空旧 fpk，产物放 `构建产物/`，记录 SHA-256。
5. **审核硬门槛**：FAQ 写明配置 `run-as=root`，或 Web 服务、后台监听进程长期以 root 运行的应用不能上架。当前 `config/privilege` 仍是 root，属于未关闭的审核风险，不得当作“已解决”。
6. **统一网关是唯一入口**：`gatewayPrefix=/app/zerotierone`、`gatewaySocket=app.sock`、socket 在 `${TRIM_APPDEST}`。不再监听 `0.0.0.0`，不再用独立端口 9994。网关 Header：`X-Trim-Userid` / `X-Trim-Isadmin` / `X-Trim-Username`；网关只校验登录，业务权限（尤其 join/leave 管理员限制）由应用自己检查。
7. **不要信任客户端传来的用户 ID**；高风险操作做管理员校验和输入校验（Network ID 16 位十六进制）。

---

## 已纠正的历史误判（不要再犯）

| 旧判断 | 正确结论 |
| --- | --- |
| `platform` 空值是错误，必须写 `x86` | 官方 FAQ：不填时**默认就是 x86**，空值合规；`x86` 仅支持 x86_64 |
| `arch = x86_64` 需要保留 | 2025-12-31 起 `arch` 已废弃，改用 `platform`；已从 manifest 移除 |
| `maintainer=ZeroTier` 是风险，要改成发布者 | 错。上游核心作者与适配发布者分离是正确的 |
| `install_dep_apps=zerotier-one` 已经可用 | 无文档依据。官方文档全文检索 `zerotier` 为 0 次；`AGENTS.md` 旧版这句话是未验证的假设 |
| Web 用 port 模式（9994/9993）才能工作 | 官方统一网关就是 iframe + `gatewayPrefix` + `gatewaySocket` + Unix Socket，已改造完成 |
| Unix Socket 默认 backlog 够用 | 默认 `request_queue_size=5`，并发下直接失败；现设 128 |
| `ZT_HOME` 环境变量能控制 ZeroTier 数据目录 | 二进制字符串只认 `ZEROTIER_HOME`，`ZT_HOME` 被忽略。当前 daemon/CLI 都走默认 `/var/lib/zerotier-one`；贸然改环境变量会导致节点身份丢失 |
| `zerotier-cli status` 输出 OFFLINE = 守护进程没启动 | exit code 0 才代表守护进程可达；ONLINE/OFFLINE 只是根服务器连通性。2.0.1 已修正 |

---

## 当前版本状态

- `manifest.version = 2.0.4`：以 2.0.2 已验证代码为基线，剔除 2.0.3 package 试验；`config/privilege` 恢复 `root`。**向前出版本，不回退 git 历史。**
- 2.0.4 代码等同 2.0.2：`manifest`/`config/privilege`/`cmd/main` 从 2.0.2 FPK 精确恢复，仅版本号与 changelog 不同；`server.py`、`ui`、回调脚本逐文件对比完全一致。真机功能基线已验证。
- 2.0.4 签名包：`构建产物/zerotierone-2.0.4-signed.fpk`，SHA256 `7956de291a564ea610382a8097282adb88bf3894643daf281ab3082de6659f3b`；解包核验版本 2.0.4、privilege=root、`cmd/main` 与 app 内容均与 2.0.2 一致，META-INF 签名三件套齐全。已 push `main`（commit `f29df6c`）；未打 tag、未发 Release。
- 历史可用包：`构建产物/zerotierone-2.0.2-cli-token-signed.fpk`（SHA256 `ec4222952521df3f106f4243424e8afec6b58a75c555139f2fb148d221159615`）；更早包 `1.3.8`/`1.3.9`/`2.0.0`/`2.0.1` 仍在 `构建产物/`。
- 2.0.3 结论保留作约束：`run-as=package` 真机验证失败（无 `CAP_NET_ADMIN`，TUN 创建失败）；其 FPK 与诊断源码已移入废纸篓，不再作为可用版本维护。
- **2.0.2 真机验证通过（2026-12-03）**：SSH 目标由用户指定（当日 `fnos2`），CLI ONLINE、网络 OK、鉴权 401/403 正确、图标 200；守护进程用户 `zerotier-one`，Web 用户 `zerotierone`，均非 root。
- **2026-12-03 22:35：模拟新用户全新安装完成** —— 用户要求先卸载、清除系统内全部 ZeroTier/ZeroTier One 运行状态与数据，再全新安装 2.0.2。已卸载并清除 A 类运行状态（保留个人项目与备份），重新上传 2.0.2 并安装；22:38 复核 `appcenter-cli list` = `2.0.2 / running`。**真机当前为全新安装的 2.0.2。**
- 会话原始记录含 `Authorization: Bearer` / `X-WorkBuddy-MCP-Context`，已从公开仓库排除（`.gitignore`）。
- 关键约束（2.0.3 真机已证实）：包用户 `zerotierone` 无 `CAP_NET_ADMIN`、不能 `sudo -n`；文档无 capabilities 声明字段。`-U` 能让控制面 ONLINE、Join 返回成功，但创建 TUN 失败：`unable to configure TUN/TAP device for TAP operation`，网络列表为空。**run-as=package + 自带核心这条路不通。**
- 全新安装后节点身份已重置：新地址 `6467a629e8`（旧 2.0.2 为 `d0160e4cac`、2.0.3 为 `048fbb7ab8`，均随清除消失）；`listnetworks=[]`，需在 ZeroTier Central 重新加入并授权。

## 真机验证环境

- SSH 目标以用户当前指定为准：2026-12-03 晚为 DDNS `fnos.gantao.us.kg`（密钥 `~/.ssh/id_ed25519`）；内网 `fnos`/`fnos2` 曾超时。地址会变，不是固定常量。
- 该域名 known_hosts 指纹不匹配时用一次性 `UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no` 只读连接，不擅自改持久 known_hosts。
- 真机路径：`target=/vol2/@appcenter/zerotierone`、`var=/vol2/@appdata/zerotierone`、`socket=/var/apps/zerotierone/target/app.sock`；身份 `/var/lib/zerotier-one`，CLI 控制目录 `/vol2/@appcenter/zerotierone/.ztctl`。
- `appcenter-cli list` 需 root 上下文（`sudo -n`），gantao 身份会 panic，不要用。

---

## 待办（按优先级）

1. 处理 `run-as=root` 审核硬伤：ZeroTier 守护进程需要 TUN/CAP_NET_ADMIN，不能直接改 package；先确认系统是否有 ZeroTier 服务可用，再决定降权路径。
2. 真机确认 `install_dep_apps=zerotier-one` 是否存在、提供什么 CLI/服务接口、token 与 socket 路径。
3. 移除全局 `pkill` / `killall` / `lsof :9993 | xargs kill -9`，避免误杀。
4. 处理 `mknod /dev/net/tun` + `chmod 666`。
5. 声明 Python 运行时（`install_dep_apps=python312` + PATH），或确认系统 python3 稳定可用。
6. ARM 架构产物、0 字节 `zerotierone.tar.gz`、遗留 `app/config/`、`LICENSE-ZeroTier` 未进包。
7. 新节点 `6467a629e8` 需在 ZeroTier Central 重新加入网络并授权（全新安装后身份已重置，`listnetworks=[]`）。

---

## 打包与签名（已验证流程）

```bash
# 证书只在首次或续期时导入，私钥留在 ~/fnos-cert/
/tmp/fnpack-1.3.3-darwin-amd64 cert import -key ~/fnos-cert/developer.key -crt ~/fnos-cert/developer.crt
/tmp/fnpack-1.3.3-darwin-amd64 cert status
/tmp/fnpack-1.3.3-darwin-amd64 build          # 自动生成 META-INF 签名文件
```

签名包内应包含 `META-INF/signature.json`、`META-INF/checksums.json`、`META-INF/developer.crt`。
独立 OpenSSL 验签 `checksums.json` 曾失败（签名原文不是简单文件字节），**以上传审核或真机安装为最终验证依据**，不要据此改包。

## 发布（验证通过后才执行）

```bash
git add -A && git commit -m "..."
git push origin main
git tag v<version> && git push origin v<version>
# .github/workflows/release-asset.yml 由 Actions 上传 构建产物/*.fpk
```
