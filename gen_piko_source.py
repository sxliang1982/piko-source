#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为 GitHub 项目 NihilDigit/piko 生成 AltStore / SideStore / BariStore 可用的 source.json。

逻辑与 GithubStore / altgen 一致：读取 GitHub Releases，挑出 iOS 的 .ipa 资产，
拼成 AltSource（apps.json）格式，版本按时间倒序排列。

用法：
    python3 gen_piko_source.py out.json                        # 原版（GitHub 直链）
    python3 gen_piko_source.py out.json --mirror https://gh-proxy.com/ \
        --images https://fastly.jsdelivr.net/gh/NihilDigit/piko@main/docs
                                                               # 国内镜像版
环境变量 GITHUB_TOKEN 可用于避免 API 限流。
"""

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

OWNER = "NihilDigit"
REPO = "piko"
BUNDLE_ID = "dev.piko.pikpak.ios"      # 从 piko-ios-arm64-*.ipa 的 Info.plist 读出
MIN_OS = "15.0"
RAW = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/main/docs"
API = f"https://api.github.com/repos/{OWNER}/{REPO}/releases?per_page=100"
TINT = "#4F7CFF"


def api_json(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "piko-altstore-source",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def norm_version(tag):
    return tag[1:] if tag.lower().startswith("v") else tag


def version_key(v):
    return [int(x) if x.isdigit() else 0 for x in re.split(r"[._-]", v)]


def pick_ipa(release):
    """挑 iOS 的 ipa 资产：优先文件名里带 ios 的，其次任意 .ipa。"""
    ipas = [a for a in release["assets"]
            if a["name"].lower().endswith(".ipa") and a["state"] == "uploaded"]
    if not ipas:
        return None
    ios = [a for a in ipas if "ios" in a["name"].lower()]
    pool = ios or ipas
    pool.sort(key=lambda a: (-a["size"], a["name"]))
    return pool[0]


def build(mirror=None, images=None):
    releases = [r for r in api_json(API)
                if not r["draft"] and not r["prerelease"]]

    versions = []
    for r in releases:
        asset = pick_ipa(r)
        if not asset:
            continue
        notes = (r.get("body") or "").strip()
        if len(notes) > 4000:                      # 源文件别写得太臃肿
            notes = notes[:4000].rstrip() + "…"
        url = asset["browser_download_url"]
        if mirror:
            url = mirror.rstrip("/") + "/" + url
        versions.append({
            "version": norm_version(r["tag_name"]),
            "date": (r["published_at"] or r["created_at"]).replace("+00:00", "Z"),
            "localizedDescription": notes,
            "downloadURL": url,
            "size": asset["size"],
            "minOSVersion": MIN_OS,
        })

    versions.sort(key=lambda v: version_key(v["version"]), reverse=True)
    if not versions:
        raise SystemExit("没有找到任何 .ipa 资产，检查仓库 Releases")

    host = (images or RAW).rstrip("/")
    app = {
        "name": "Piko",
        "bundleIdentifier": BUNDLE_ID,
        "developerName": "NihilDigit",
        "subtitle": "PikPak 第三方客户端",
        "localizedDescription": (
            "优雅、易用、高性能的 PikPak 客户端。支持在线播放、字幕检索与校准、"
            "离线下载、多账号与全端同步。\n\n"
            "本条目中的安装包均为作者 GitHub Actions 从源码公开构建的未签名 .ipa"
            "（iOS 15+），安装时由 SideStore / BariStore 自行签名。"
        ),
        "iconURL": f"{host}/icon.png",
        "tintColor": TINT,
        "category": "utilities",
        "screenshots": [
            f"{host}/screenshots/hero.jpg",
            f"{host}/screenshots/feed.jpg",
            f"{host}/screenshots/links.jpg",
            f"{host}/screenshots/tools.jpg",
            f"{host}/screenshots/customize.jpg",
        ],
        "versions": versions,
        "appPermissions": {
            "entitlements": [],
            "privacy": {
                "NSPhotoLibraryAddUsageDescription":
                    "用于把下载或截图保存到相册。",
                "NSLocalNetworkUsageDescription":
                    "用于局域网内播放与设备发现。",
            },
        },
    }

    cn = bool(mirror)
    return {
        "name": "Piko 源（国内镜像）" if cn else "Piko 源",
        "identifier": "dev.piko.altstore.source.cn" if cn else "dev.piko.altstore.source",
        "subtitle": ("GitHub Release 同步 · gh-proxy 加速" if cn
                     else "Piko 官方 GitHub Release 自动同步"),
        "description": (
            ("安装包走 gh-proxy 镜像加速，图标与截图走 jsDelivr；"
             "内容与原版源完全一致，适合直连 GitHub 较慢的网络。"
             if cn else
             "自动抓取 https://github.com/NihilDigit/piko 的 iOS .ipa 发布，"
             "保留最近若干版本，新版本发布后刷新源即可检测到更新。")
        ),
        "iconURL": f"{host}/icon.png",
        "headerURL": f"{host}/banner.jpg",
        "website": f"https://github.com/{OWNER}/{REPO}",
        "tintColor": TINT,
        "featuredApps": [BUNDLE_ID],
        "apps": [app],
        "news": [{
            "title": "Piko 源已同步",
            "identifier": "sync-" + versions[0]["version"],
            "caption": "最新版本 " + versions[0]["version"],
            "date": versions[0]["date"],
            "tintColor": TINT,
            "notify": False,
        }],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="source.json")
    ap.add_argument("--mirror", help="下载链接前缀，例如 https://gh-proxy.com/")
    ap.add_argument("--images", help="图标/截图前缀，例如 jsDelivr 地址")
    args = ap.parse_args()

    data = build(args.mirror, args.images)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"已写入 {args.out}：{len(data['apps'][0]['versions'])} 个版本，"
          f"最新 {data['apps'][0]['versions'][0]['version']}"
          f"（生成于 {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}）")


if __name__ == "__main__":
    main()
