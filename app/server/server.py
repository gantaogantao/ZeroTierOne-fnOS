#!/usr/bin/env python3
"""ZeroTier One Web UI - served through fnOS unified gateway (Unix socket)."""

import json
import os
import subprocess
from http.server import SimpleHTTPRequestHandler
from socketserver import ThreadingMixIn, UnixStreamServer
from urllib.parse import urlparse

# 网关公开路径，须与 app/ui/config 的 gatewayPrefix 和 manifest.appname 一致
PREFIX = "/app/zerotierone"

UI_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui")
SOCKET_PATH = os.path.join(os.environ.get("TRIM_APPDEST", "/var/apps/zerotierone/target"), "app.sock")

ZT_CLI = None
ZT_HOME = None
ZT_CTL_DIR = None


def init_paths():
    global ZT_CLI, ZT_HOME, ZT_CTL_DIR
    appdest = os.environ.get("TRIM_APPDEST", "")
    pkgvar = os.environ.get("TRIM_PKGVAR", "")
    ZT_CTL_DIR = os.environ.get("ZEROTIER_CTL_DIR", "")

    if appdest:
        ZT_CLI = os.path.join(appdest, "zerotier", "zerotier-cli")
    if pkgvar:
        ZT_HOME = os.path.join(pkgvar, "zerotier-one")

    if not ZT_CLI or not os.path.exists(ZT_CLI):
        ZT_CLI = "/usr/bin/zerotier-cli"
    if not ZT_HOME:
        ZT_HOME = "/var/lib/zerotier-one"


def zt_base_args():
    """降权后不能直接读 /var/lib/zerotier-one 的 authtoken.secret。

    root 生命周期脚本已把令牌复制到应用用户可读目录，用 -D 指过去。
    """
    return ["-D" + ZT_CTL_DIR] if ZT_CTL_DIR else []


def zt_status():
    """返回 (running, detail)。

    exit code 0 表示 CLI 已连上本地守护进程；输出里的 ONLINE/OFFLINE 只代表
    ZeroTier 根服务器连通性，不能当作守护进程是否启动。
    """
    try:
        env = os.environ.copy()
        if ZT_HOME:
            env["ZT_HOME"] = ZT_HOME
        result = subprocess.run(
            [ZT_CLI] + zt_base_args() + ["status"],
            capture_output=True,
            text=True,
            env=env,
            timeout=5,
        )
        detail = (result.stdout or result.stderr or "").strip()
        if result.returncode == 0:
            return True, detail
        return False, detail or "zerotier-cli status failed"
    except Exception as exc:
        return False, str(exc)


def is_zt_running():
    return zt_status()[0]


def get_networks():
    try:
        env = os.environ.copy()
        if ZT_HOME:
            env["ZT_HOME"] = ZT_HOME
        result = subprocess.run(
            [ZT_CLI] + zt_base_args() + ["-j", "listnetworks"],
            capture_output=True,
            text=True,
            env=env,
            timeout=5,
        )
        if result.returncode != 0:
            return []
        return [
            {
                "nwid": net.get("nwid", ""),
                "name": net.get("name", ""),
                "status": net.get("status", "UNKNOWN"),
                "type": net.get("type", ""),
                "mac": net.get("mac", ""),
                "mtu": net.get("mtu", 0),
                "dhcp": net.get("dhcp", False),
                "assignedAddresses": net.get("assignedAddresses", []),
            }
            for net in json.loads(result.stdout)
        ]
    except Exception:
        return []


def run_zt_cmd(args):
    try:
        env = os.environ.copy()
        if ZT_HOME:
            env["ZT_HOME"] = ZT_HOME
        result = subprocess.run(
            [ZT_CLI] + zt_base_args() + args,
            capture_output=True,
            text=True,
            env=env,
            timeout=10,
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as exc:
        return False, "", str(exc)


class ZeroTierHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=UI_DIR, **kwargs)

    def translate_path(self, path):
        # 网关转发时请求路径带 PREFIX，静态文件需去掉前缀后再映射到 UI 目录
        path = urlparse(path).path
        if path.startswith(PREFIX):
            path = path[len(PREFIX):] or "/"
        if path.endswith("/"):
            path += "index.html"
        rel = os.path.normpath(path.lstrip("/"))
        if rel.startswith(".."):
            rel = "index.html"
        return os.path.join(UI_DIR, rel)

    def _gateway_user(self):
        # 网关前置校验 NAS 登录态后透传用户上下文
        uid = self.headers.get("X-Trim-Userid", "")
        is_admin = self.headers.get("X-Trim-Isadmin", "").lower() == "true"
        return uid, is_admin

    def _require_user(self):
        uid, _ = self._gateway_user()
        if not uid:
            self.send_json({"error": "Unauthorized"}, 401)
            return False
        return True

    def _require_admin(self):
        uid, is_admin = self._gateway_user()
        if not uid:
            self.send_json({"error": "Unauthorized"}, 401)
            return False
        if not is_admin:
            self.send_json({"error": "Administrator required"}, 403)
            return False
        return True

    def do_GET(self):
        path = urlparse(self.path).path
        if path == PREFIX + "/api/status":
            if self._require_user():
                running, detail = zt_status()
                payload = {"running": running, "networks": get_networks(), "status": detail}
                if not running:
                    # 让前端能显示具体失败原因，而不是笼统的 OFFLINE
                    payload["error"] = detail
                self.send_json(payload)
            return
        super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path not in (PREFIX + "/api/join", PREFIX + "/api/leave"):
            self.send_json({"error": "Not found"}, 404)
            return
        # 加入/退出网络会改变 NAS 网络拓扑，仅管理员可操作
        if not self._require_admin():
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self.send_json({"success": False, "error": "Invalid request"}, 400)
            return

        network_id = data.get("networkId", "")
        # ZeroTier Network ID 为 16 位十六进制
        if len(network_id) != 16 or any(c not in "0123456789abcdefABCDEF" for c in network_id):
            self.send_json({"success": False, "error": "Invalid Network ID"}, 400)
            return

        action = "join" if path.endswith("/join") else "leave"
        success, _, stderr = run_zt_cmd([action, network_id.lower()])
        if success:
            self.send_json({"success": True})
        else:
            self.send_json({"success": False, "error": stderr or "Operation failed"})

    def send_json(self, data, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def log_message(self, fmt, *args):
        pass


class GatewayServer(ThreadingMixIn, UnixStreamServer):
    daemon_threads = True
    # 默认 backlog 仅 5，桌面端轮询 + 突发请求会直接被内核拒绝
    request_queue_size = 128


def main():
    init_paths()
    if os.path.exists(SOCKET_PATH):
        os.unlink(SOCKET_PATH)
    with GatewayServer(SOCKET_PATH, ZeroTierHandler) as httpd:
        os.chmod(SOCKET_PATH, 0o666)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
