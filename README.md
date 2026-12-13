# Shadowrocket 与 FlClash 分流去广告

[![每日同步](https://github.com/osuphi/shadowrocket-startup-ads/actions/workflows/sync.yml/badge.svg?branch=main)](https://github.com/osuphi/shadowrocket-startup-ads/actions/workflows/sync.yml)　[应用覆盖](Coverage.md) · [更新记录](CHANGELOG.md) · [反馈问题](https://github.com/osuphi/shadowrocket-startup-ads/issues)

为不同 App 选择直连或代理，同时拦截广告域名。请自备节点订阅。iPhone 还可以单独安装开屏模块。

**第一次使用建议选均衡版。** [手机复制配置地址](routing/README.md#导入和更新) · [电脑下载脚本](desktop/README.md#下载脚本) · [只安装开屏模块](#安装模块)

## 下载与导入

每台设备选一个版本。手机长按「配置地址」复制链接，电脑右键「下载脚本」另存为 `.js` 文件。

| 版本 | 适合谁 | Shadowrocket | FlClash |
| --- | --- | --- | --- |
| 兼容版 | 优先兼顾登录、支付和播放 | [配置地址](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Precision.conf) | [下载脚本](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing.js) |
| **均衡版** | 日常使用，新增广告域名需多组来源确认 | [配置地址](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Balanced.conf) | [下载脚本](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing-Balanced.js) |
| 增强版 | 扩大广告覆盖，误拦风险较高 | [配置地址](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Enhanced.conf) | [下载脚本](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing-Enhanced.js) |

三个版本都为国内直播、通讯、支付设置了独立策略组，也将 Steam 下载和商店分开处理。均衡版和增强版还可以分别为 Netflix、Disney+、Max、Spotify、Telegram、X、Instagram、Facebook、WhatsApp 和 TikTok 选择线路。

### Shadowrocket 手机分流

1. 保留旧配置，复制上表的**配置地址**。打开「配置」，添加远程配置，粘贴地址并下载。
2. 选中下载的文件，点「使用配置」。回到首页，把「全局路由」设为「配置」，继续使用自己的节点。
3. 等待规则集加载完成，试一下常用 App。只用分流和域名拦截时，无需安装证书或开启 HTTPS 解密。

[查看可复制的完整地址、策略组和更新方法 →](routing/README.md)

### FlClash 电脑分流

1. 下载所选版本的脚本。打开「配置」，在当前订阅的卡片菜单里选择「扩展」。
2. 选择「脚本」→「前往配置脚本」→「+」→「通过文件导入」，选择下载的 `.js` 文件。
3. 返回扩展页，选中脚本并「立即应用」。使用「规则」模式，在「精细分流 · 节点选择」里选择可用节点。

脚本会替换当前生效的路由规则，保留节点、DNS 和 TUN 设置。[如何更新脚本或恢复原订阅分流 →](desktop/README.md)

## 安装模块

**仅适用于 Shadowrocket，可选。** 三个版本共用同一份 [StartupAds.module](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/StartupAds.module)，也可以搭配你原有的分流配置。

> [!IMPORTANT]
> 模块中的 HTTPS 请求改写需要在本机启用解密。列入解密范围的主机上，正常请求也可能被解密。请先阅读[安装步骤与证书说明](docs/module.md)，只使用自己生成并保管的证书。

[查看哪些 App 已有规则](Coverage.md) · [查看模块更新状态](UpdateStatus.json)

## 更新与恢复

| 想做什么 | 操作 |
| --- | --- |
| 更新手机规则 | 刷新当前远程配置及规则集。已安装的开屏模块需在模块页单独更新。 |
| 更新电脑规则 | 规则集按天刷新。新增策略组或切换版本时，替换本地脚本并重新应用。 |
| 安装模块后 App 异常 | 先只停用模块，保持节点和分流不变，再重试同一操作。 |
| 切换分流后登录或播放异常 | 保持节点不变，换回兼容版或原配置对比。电脑可停用扩展并重新应用原订阅。 |

### 自动更新遇到故障时

仓库每天北京时间约 09:23 检查上游，客户端另行刷新。[查看各版本规则数与来源](routing/Profiles.json)。若同步失败，先看[最近一次运行](https://github.com/osuphi/shadowrocket-startup-ads/actions/workflows/sync.yml)和[各来源状态](SyncStatus.json)。单个来源暂时不可用时，项目会尝试沿用上次校验通过的名单，通常无需更换下载地址。

仍有问题可[提交 Issue](https://github.com/osuphi/shadowrocket-startup-ads/issues/new)。请说明客户端版本、所选分流、受影响的 App、复现步骤和切回旧配置后的结果。**请勿上传订阅链接、节点、证书、账号、完整请求或原始日志。**

## 项目说明

[规则来源与筛选方式](routing/README.md#多源广告筛选) · [构建、测试与故障回退](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

开屏模块基于 [fmz200/wool_scripts](https://github.com/fmz200/wool_scripts) 筛选和修改。项目代码及模块采用 [GPL v3](LICENSE)，业务规则采用 [GPL v2](routing/lists/LICENSE)，广告规则采用 [GPL v3](routing/ads/LICENSE)。各来源和署名见[许可说明](CONTRIBUTING.md#来源与许可)。
