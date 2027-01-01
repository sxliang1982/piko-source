# Piko AltStore 源（自动更新 + 国内加速）

为 [NihilDigit/piko](https://github.com/NihilDigit/piko) 的 iOS 未签名 `.ipa` 生成 AltSource（`source.json`），
可在 **BariStore / SideStore / AltStore** 里作为「源」添加，发布新版后刷新源即可看到升级提示。

## 两个源地址，任选其一

| 版本 | 源地址 | 说明 |
| --- | --- | --- |
| 直连版 | `https://sxliang1982.github.io/piko-source/source.json` | GitHub Pages，返回 `application/json` |
| **国内镜像版** | `https://fastly.jsdelivr.net/gh/sxliang1982/piko-source@main/docs/source-cn.json` | jsDelivr 取源，安装包走 gh-proxy 加速 |

两个源的 bundle 与版本完全一致，只是「拉源的域名」和「下安装包的链路」不同，**不要同时添加**（同一 App 会重复）。

如果 gh-proxy 某天挂掉，把 `docs/source-cn.json` 里的 `https://gh-proxy.com/` 换成 `https://ghproxy.net/`
（或重新生成：`--mirror https://ghproxy.net/`）即可，其余内容不用改。

## 文件说明

- `gen_piko_source.py`：抓 GitHub Releases，挑 iOS `.ipa`，输出 `source.json`（只依赖 Python 标准库）
- `docs/source.json`：直连版成品；`docs/source-cn.json`：国内镜像版成品
- `.github/workflows/update-source.yml`：每天重跑两个版本、自动提交，并刷新 jsDelivr 缓存

## 本地生成

```bash
# 直连版
python3 gen_piko_source.py source.json

# 国内镜像版（安装包走 gh-proxy，图标/截图走 jsDelivr）
python3 gen_piko_source.py source-cn.json \
  --mirror https://gh-proxy.com/ \
  --images https://fastly.jsdelivr.net/gh/NihilDigit/piko@main/docs
```

带 token 可避免 GitHub API 限流：`GITHUB_TOKEN=ghp_xxx python3 gen_piko_source.py ...`

## App 元信息（读自 ipa 的 Info.plist）

| 字段 | 值 |
| --- | --- |
| Bundle ID | `dev.piko.pikpak.ios` |
| 显示名 | Piko |
| 最低系统 | iOS 15.0 |
| 架构 | arm64 |
| 收录版本 | 1.5.0 / 1.6.0 / 1.7.0 / 1.7.1 / 1.8.0 |

作者从 v1.5.0 才开始发布 iOS 包，更早的 release 没有 ipa。

## 注意

- jsDelivr 对分支引用有缓存（最长 12 小时），workflow 里已加 `purge` 请求，通常几分钟内就能拿到最新版；急用可手动打开 `https://purge.jsdelivr.net/gh/sxliang1982/piko-source@main/docs/source-cn.json` 刷新。
- 安装包是作者 GitHub Actions 构建的**未签名** ipa，安装时由 BariStore 用自己的证书重签。
- 签名 7 天到期续签（`baristore refresh`）与这里的版本更新是两回事。
- 第三方加速域名随时可能失效，长期稳定仍建议用直连版（GitHub Pages）。
