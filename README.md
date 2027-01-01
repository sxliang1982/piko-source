# Piko AltStore 源（自动更新）

为 [NihilDigit/piko](https://github.com/NihilDigit/piko) 的 iOS 未签名 `.ipa` 生成 AltSource（`source.json`），
可在 **BariStore / SideStore / AltStore** 里作为「源」添加，发布新版后刷新源即可看到升级提示。

当前收录版本：1.5.0 → 1.8.0（更早的 release 作者没有上传 ios ipa）。

App 信息（从 ipa 的 Info.plist 读出）：

| 字段 | 值 |
| --- | --- |
| Bundle ID | `dev.piko.pikpak.ios` |
| 显示名 | Piko |
| 最低系统 | iOS 15.0 |
| 架构 | arm64 |

## 文件说明

- `gen_piko_source.py`：抓取 GitHub Releases，挑 iOS `.ipa`，输出 `source.json`（只依赖 Python 标准库）
- `source.json`：已生成好的成品，可直接托管
- `.github/workflows/update-source.yml`：每天自动重跑并把结果提交到 `docs/source.json`

## 本地生成

```bash
python3 gen_piko_source.py source.json
# 带 token 可避免 API 限流
GITHUB_TOKEN=ghp_xxx python3 gen_piko_source.py source.json
```

## 做一个可长期使用的源地址

1. 新建一个公开仓库（例如 `piko-source`），放入本目录的全部文件；
2. 推到 `main` 分支；
3. 仓库 **Settings → Pages**，Source 选 `Deploy from a branch`，分支选 `main`、目录选 `/docs`；
4. 源地址（已部署好）：

   ```
   https://sxliang1982.github.io/piko-source/source.json
   ```

5. 在 BariStore 里添加这个地址，刷新即可看到 Piko。

Actions 默认每天 03:00 UTC 跑一次，也可在 Actions 页面手动 `Run workflow`。

## 注意

- 源里的 `downloadURL` 指向 GitHub Release 的原始文件，国内直连可能较慢；需要的话可自行改成镜像前缀（例如 `https://ghproxy.net/https://github.com/...`），但第三方镜像稳定性自负。
- 安装包是作者 GitHub Actions 构建的**未签名** ipa，安装时由 BariStore 用自己的证书重签。
- 签名 7 天到期续签（`baristore refresh` 或 SideStore 后台刷新）与这里的版本更新是两回事。
