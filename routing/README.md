# Shadowrocket 分流指南

[返回首页](../README.md) · [开屏模块](../docs/module.md) · [FlClash 桌面版](../desktop/README.md) · [规则来源](#多源广告筛选)

分流配置负责决定哪些连接直连、哪些使用节点、哪些广告域名被拒绝。你需要已有的可用节点。三个版本均使用系统 DNS，默认关闭 HTTPS 解密。

## 导入和更新

### 1. 复制一个配置地址

**均衡版 · 推荐日常使用**

保留兼容版规则，额外拦截至少两组来源共同收录的域名。

```text
https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Balanced.conf
```

**兼容版 · 优先兼顾日常功能**

只使用精选广告名单。原先订阅 `Shadowrocket-Precision.conf` 的用户继续使用这个地址。

```text
https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Precision.conf
```

**增强版 · 优先扩大广告覆盖**

包含均衡版的拦截范围，继续纳入符合条件的单源广告域名和部分跟踪主机，误拦风险较高。

```text
https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Enhanced.conf
```

### 2. 下载并启用

1. 保留当前可用的配置，方便随时切回。在 Shadowrocket 的「配置」页添加远程配置，粘贴上面的完整地址。
2. 下载完成后，点击对应文件，选择「使用配置」。首页继续使用自己的节点，将「全局路由」设为「配置」。
3. 等待远程规则集加载。打开策略组，确认「选择节点」指向可用线路，「拦截广告」为 `REJECT`。
4. 保持节点不变，先试登录、播放和常用服务。需要按接口去开屏广告时，再按[模块指南](../docs/module.md)操作。

请使用 `.conf` 地址。`ads/` 和 `lists/` 下的 `.list` 文件由配置自动引用，无法单独作为完整分流配置使用。

### 3. 设置更新

在「设置 → 配置」中开启自动后台更新，可选每天一次，并允许 iOS 后台 App 刷新。菜单名称随版本可能不同，参考 [Shadowrocket 社区手册](https://github.com/LOWERTOP/Shadowrocket/wiki)。

三个配置各自带有 `update-url`，刷新会保留当前版本。想换版本时，添加另一个地址并切换使用。远程更新可能覆盖直接修改的内容，证书和个人设置请保存在本机的扩展配置中。若同时使用开屏模块，切换后检查当前扩展配置和模块是否启用。

## 策略组怎么选

客户端可能保留你之前的选择。遇到异常时，可以先按下表核对。

| 场景 | 默认行为 | 建议 |
| --- | --- | --- |
| 国内通讯、支付、直播、运营商 | 直连 | 微信、支付宝、斗鱼等异常时，先看是否命中了相应策略组 |
| Steam | 登录和下载直连，商店和社区跟随节点 | 下载慢时只调整「Steam 登录/下载」 |
| Apple | 常规服务直连，海外服务跟随节点 | 推送域名优先直连 |
| Microsoft | 下载直连，微软服务、Bing 和 OneDrive 可单独选线 | 先确认出问题的是下载、登录还是云盘 |
| OpenAI、YouTube、Google、GitHub | 跟随「选择节点」 | 可只切换某一组的地区 |
| 广告域名 | `REJECT` | 临时设为 `DIRECT` 可帮助定位域名误拦，测试后恢复 |
| 其他流量 | 国内网站直连，其余进入「漏网之鱼」 | 若行为不符，检查是否有其他模块或本地规则优先生效 |

**均衡版和增强版另有 10 个策略组**，默认跟随「选择节点」。

- 视频和音乐包括 Netflix、Disney+、Max、Spotify 和 TikTok。
- 社交和通信包括 Telegram、X / Twitter、Instagram、Facebook 和 WhatsApp。

这些组按[域名清单](extended_policy.json)匹配，排在已有业务规则之后、`GEOIP` 和最终兜底之前。应用直接连接 IP 时，可能不会命中对应服务组。

## 广告效果与兼容性

如果登录、支付或播放异常，每次只改变一个设置，再重复相同操作。

1. 刚启用了开屏模块时，先停用模块。若恢复正常，记录 App 和触发场景。
2. 怀疑域名误拦时，可临时切换「拦截广告」组，或改用兼容版。仍异常时，切回此前正常的配置。
3. 如果所有配置下都出现问题，检查节点和网络本身。例如，已有中国广电 App 在启用 VPN 后闪退的反馈，域名直连仍会保留系统 VPN 连接。

[提交问题](https://github.com/osuphi/shadowrocket-startup-ads/issues/new)时只需说明应用版本、使用的配置、命中域名和上述对照结果。请隐去账号、节点和所有请求参数。

## 多源广告筛选

| 来源 | 用途 |
| --- | --- |
| [HaGeZi Multi LIGHT](https://github.com/hagezi/dns-blocklists#light) | 生成兼容版精选名单，同时参加另两个版本的筛选 |
| [EasyList](https://easylist.to/easylist/easylist.txt) 和 [EasyList China](https://easylist-downloads.adblockplus.org/easylistchina.txt) | 只取无条件完整域名，两份名单合计一票 |
| [AdGuard DNS](https://github.com/AdguardTeam/AdGuardSDNSFilter) | 采用 AdGuard 自有广告服务器分区，包括中文和移动广告。汇编中的 EasyList 和跟踪分区不额外投票 |
| [Peter Lowe](https://pgl.yoyo.org/adservers/) 和 [乘风](https://github.com/xinggsf/Adblock-Plus-Rule) | 仅用完整主机名交叉核对。快照保存 SHA-256 摘要 |

**精确匹配与后缀匹配。** `DOMAIN,example.org` 只匹配这个主机。`DOMAIN-SUFFIX,example.org` 还会匹配 `img.example.org`。因此条目数量不能直接说明覆盖率。

- 兼容版保留精选广告端点和少量审核过的后缀。均衡版新增的后缀必须进入审核清单、通过多组来源确认，并得到 EasyList 系列或 AdGuard 的支持。
- 增强版还允许部分名称明确指向广告服务器的独立域名，以及人工核对、由 HaGeZi 和 Peter Lowe 共同收录的广告网络扩大为后缀拦截。发现已知受保护的子域或放行例外后，退回逐个主机筛选。
- 带路径或第三方条件的 EasyList 规则不会直接扩大为整站拦截。增强版中仅由 HaGeZi 支持的新增主机须有明确广告特征或列入已审核的 App 专项名单。明确命名为跟踪器的新增主机仍需多组来源支持。
- [Profiles.json](Profiles.json) 的 `added` 列出新增域名及来源，`suffixes` 列出其中启用后缀匹配的域名，`mobile_matches` 列出国内 App 专项主机。后者和[开屏模块清单](../Coverage.md)分开统计。

## 分流优先级和完整性检查

配置按顺序匹配。国内通讯、支付、直播、Steam 国内下载等规则先于广告名单。以下几处优先级尤其容易被宽泛规则覆盖。

- **登录与推送**　Microsoft Authenticator 的 `cable.auth.com`、`app-site-association.cdn-apple.com` 和 `app-site-association.networking.apple` 精确直连。[微软排查说明](https://learn.microsoft.com/en-us/entra/identity/authentication/passkey-faq#why-do-cross-device-sign-in-and-registration-fail-with-device-couldnt-connect) · [Apple 推送域名说明](https://support.apple.com/en-euro/101555)
- **共享域名**　微信的 `wx.gtimg.com`、`lbs.gtimg.com` 先于国内网站的 `gtimg.com`。指定 Google 子域优先于 YouTube 的 `gvt1.com` 和 `gvt2.com`。Apple 只接管已审核的 `akadns.net` 子域。
- **下载与云服务**　`xz.sycontroller.com` 按完整域名归入 Steam 下载。OneDrive 使用 `1drv.ms` 后缀。OpenAI 只匹配专属域名和已审核的端点，避免把无关的共享登录、支付和错误上报服务一起分组。

[分流状态](Status.json)记录上游提交、校验样例和优先级重叠。自动化检查能发现规则冲突，不能替代真实设备上的网络、播放和登录测试。详见[构建与回退](../CONTRIBUTING.md)及[来源与许可](../CONTRIBUTING.md#来源与许可)。
