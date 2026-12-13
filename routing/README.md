# Shadowrocket Precision v3

这是一份以正常业务功能优先的公开分流配置，针对原先将大范围广告域名名单置于服务规则之前的做法进行结构调整。它不是“全部 App 实测无误拦”或“去除全部广告”的承诺。

## 导入和更新

默认兼容版地址如下。均衡版与增强版的独立订阅链接见[版本选择](../README.md#下载与导入)。

https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Precision.conf

在 Shadowrocket 配置页添加该远程配置，下载并“使用配置”，等待远程规则资源加载完成。保留旧配置，首页继续使用现有节点订阅；全局路由选择“配置”。这份文件不包含节点、订阅密码或证书。

首次测试保持节点与模块状态和之前正常时一致。确认直播、登录、支付等功能后，再逐个启用需要的去广告模块。模块可能有独立的误拦或解密兼容性问题，主配置的保护不能覆盖所有外部模块行为。

在 Shadowrocket“设置 → 配置”开启自动后台更新，间隔选 1 天，同时允许 iOS 后台 App 刷新。仓库每天北京时间约 09:23 先下载规则源的固定提交快照，经过生成、校验后发布；手机再按自身调度刷新。两个调度都不保证精确时刻。

文件包含公开的 update-url，因此整份框架和规则资源都可以远程刷新。手工编辑该远程配置可能在更新时被覆盖，长期自定义应使用单独副本。已有策略组保存的选择也可能覆盖默认值，请检查国内直播、国内通讯、国内支付、运营商服务、国内网站、Apple、Steam 下载为 DIRECT；海外服务跟随“选择节点”；“拦截广告”为 REJECT。

如果继续使用需要 HTTPS 解密的去开屏模块，推荐在导入远程配置后，点击它 →“扩展配置”，使用生成的本地扩展配置。在该本地扩展配置中保存自己的证书、解密开关和其他个人设置，再启用需要的模块；不要把这些私人内容写进远程仓库。远程基础配置和规则仍由仓库维护，本地扩展的设置优先于被包含的基础配置。该方式依据下方社区手册的“扩展配置/包含配置”和“自动更新”说明，尚未在你的手机验证。首次更换配置时，解密和模块状态需在当前使用的配置上检查一次。

客户端的使用和自动更新路径依据 [LOWERTOP 社区手册](https://github.com/LOWERTOP/Shadowrocket/wiki)，不是开发商官方操作手册。

## 这次解决的结构问题

- Microsoft Authenticator 的 iOS 跨设备通行密钥连接使用三个精确直连规则：`cable.auth.com`、`app-site-association.cdn-apple.com` 和 `app-site-association.networking.apple`。这些规则优先于广告和服务分类，更新当前远程配置后生效。域名见 [微软的通行密钥排查说明](https://learn.microsoft.com/en-us/entra/identity/authentication/passkey-faq#why-do-cross-device-sign-in-and-registration-fail-with-device-couldnt-connect)。
- Apple 推送的 `push.apple.com` 及其子域优先直连。Steam 实际下载跳转使用的 `xz.sycontroller.com` 按完整域名加入「Steam 登录/下载」，与商店和社区分开。桌面 v4 也读取同一批分类名单。[Apple 推送域名说明](https://support.apple.com/en-euro/101555)
- 广告层不再直接加载旧的 AdvertisingLite 全量域名文件。改从 [HaGeZi Multi LIGHT](https://github.com/hagezi/dns-blocklists#light) 提取已列出的明确广告端点。除少量明确审核的广告域族外，输出使用精确 DOMAIN，不把单个主机扩大成整域及所有子域。
- 消息、接口、统计、故障上报、配置和推送的名称不因被上游收录就自动封禁。维护明确功能保护范围；国内通讯、支付、直播和 Apple 系统服务优先于广告名单。
- 新增国内直播、国内通讯、国内支付、运营商服务四个策略组。补齐斗鱼及 CDN、虎牙、微信、钉钉、支付宝、银联、移动、电信、联通分类；广电的 10099.com.cn 仅作域名直连，并不能关闭系统 VPN 或保证修复其闪退。
- OpenAI 仅使用明确的专属域名和已审核端点，不按共享 ASN、关键词或所有 Sentry/Auth0/Stripe 流量归类。共享服务正常通行。
- Google、YouTube、GitHub、Apple、Microsoft、Bing/Copilot、OneDrive、Steam 等保留独立分组。业务规则标准化为域名规则；只有国内基线保留国内 CIDR，避免业务类共享 IP 覆盖无关 App。OneDrive 的 1drv.ms 使用明确后缀，不再依赖包含“1drv”的任意域名关键词。
- Apple、China 的主文件和域名伴随文件在生成时配对合并。根据实际优先级删除较后位置的重复精确匹配。不同范围规则的包含关系仍由顺序决定，不声称不存在全部语义重叠。
- DNS 沿用 system；不擅自开启新的 DNS 劫持、全局回落直连或 HTTPS 解密。MITM 默认关闭，不携带证书。现有首页节点订阅继续使用。

## 广告效果与兼容性

初次构建从 HaGeZi LIGHT 的 79,665 个域名提取 1,281 条保守广告规则。条目数量不代表实际拦截率或兼容性保证；后续数量会随上游变化。

正常直播和业务功能优先，斗鱼及部分应用的开屏广告可能保留。独立开屏模块处理具体路径，涉及 HTTPS 解密时有自己的兼容性边界；这份配置不会自动启用它，也未为斗鱼新增未经设备验证的重写。

中国广电 App 在任何规则下开启代理均闪退，需要作为 VPN 环境兼容性问题单独验证。仅凭这一现象不能认定 App 主动检测 VPN，也不能保证加直连即可解决。

## 多源广告筛选

兼容版沿用 `ads/ConservativeAds.list`。均衡版和增强版分别引用 `ads/BalancedAds.list` 和 `ads/EnhancedAds.list`。每份配置的自动更新地址都指向它自己的版本。三份配置保留原有业务规则和顺序，每个版本都执行分流、功能主机和开屏模块联合检查。均衡版和增强版在原有业务规则之后、GEOIP 和最终兜底之前补充 10 个策略组，域名清单见 [extended_policy.json](extended_policy.json)。这些分组使用域名匹配，不能识别仅使用 IP 地址的连接。

| 公开来源 | 处理方式 |
| --- | --- |
| [HaGeZi Multi LIGHT](https://github.com/hagezi/dns-blocklists) | 原有兼容版来源，原始域名同时参加额外筛选。 |
| [EasyList](https://easylist.to/easylist/easylist.txt) 与 [EasyList China](https://easylist-downloads.adblockplus.org/easylistchina.txt) | 仅选明确的完整域名声明。两份列表合计最多一票。 |
| [AdGuard DNS](https://github.com/AdguardTeam/AdGuardSDNSFilter) | 仅使用 AdGuard 自有广告服务器分区，包括中文和移动广告。忽略其收录的 EasyList、EasyPrivacy 和跟踪器分区的票数，读取全表可识别的放行例外。 |
| [Peter Lowe](https://pgl.yoyo.org/adservers/) | 使用 hosts 格式，按完整主机名交叉核对。 |
| [乘风](https://github.com/xinggsf/Adblock-Plus-Rule) | 核对不带条件的域名规则。只接收明确的主机，不把网页路径或脚本转为整域拦截。 |

补充名单由 `ad_profiles.py` 独立生成。候选来自 HaGeZi、EasyList、EasyList China 或 AdGuard。Peter Lowe 和乘风仅作交叉核对，快照只保存主机、例外及例外上级域名的 SHA-256。每个来源单独校验、保存和回退。源计数有重叠，不能直接相加。

- **均衡版**要求至少两组来源同时列出同一个完整域名。EasyList 与 EasyList China 合计一组。独立域名和随机名称都可入选，无需以 `ads` 开头。名称明确指向跟踪的主机留给增强版。不同名单可能共享上游。
- **增强版**包含均衡版，并接受 EasyList 系列和 AdGuard 广告分区中无条件的完整域名规则，如 `||example.org^`。只有 HaGeZi 命中的主机须具备广告端点特征，或属于已审核的国内 App 专项主机。专项名单不会凭空增加来源票数，失去上游支持时不再加入。名称明确指向跟踪的主机至少需要两组来源。带路径、资源类型、第三方条件的 EasyList 规则不会变成整站拦截。
- 新增规则默认用 `DOMAIN` 精确匹配。例如拦截 `example.org` 不会连带拦截 `www.example.org`。均衡版只允许审核清单内的独立广告网络扩大为后缀匹配，且至少两组来源确认，其中一组须为 EasyList 系列或 AdGuard。增强版也允许人工核对的 HaGeZi 与 Peter Lowe 共同收录的广告网络，以及多源确认、名称明确指向广告服务器或广告交易网络的独立域名。
- 发现已知受保护子域或子域例外时，取消对应后缀覆盖，再逐个主机筛选。新策略组内只允许 `service_ad_hosts` 中通过来源筛选的端点加入额外拦截。原兼容版名单不受这些调整影响。
- 两个版本均跳过模块所需主机、正常请求样例、登录和支付等功能端点、已分组业务域名和可识别的上游例外。国内地理兜底后缀仍可被更具体的广告主机命中。
- 需要额外保护时，在 `policy.json` 的 `extra_ad_exceptions` 中记录域名和原因。该名单只限制新增规则。若兼容版本身误拦，需修改 `protected_suffixes` 并增加回归样例。
- [Profiles.json](Profiles.json) 的 `added` 列出相对兼容版增加的域名及来源，`suffixes` 列出其中启用后缀匹配的域名。开屏模块、MITM 范围、DNS 和节点设置不会随版本切换而由本项目扩大。

EasyList 与 EasyList China 的过滤数据来自 The EasyList authors (https://easylist.to/) 及 EasyList China 贡献者，按原始文件标明的[许可](https://easylist.to/pages/licence.html)选择 [GPL v3](ads/LICENSE)。本项目将公开文本筛选、去重并转换为 Shadowrocket 规则。Peter Lowe 与 xinggsf 为交叉核对来源。订阅地址及原始输入的 SHA-256 见仓库根目录 `snapshots` 中各来源的 JSON。

AdGuard DNS 过滤数据按其 [GPL v3 许可](https://github.com/AdguardTeam/AdGuardSDNSFilter/blob/master/LICENSE)筛选、抽样和转换。若来源结构异常、关键分区缺失或大幅缩减，则仅回退这个来源。每日同步还从该文件未参与投票的域名中按 SHA-256 固定抽取约 1/32，排除可识别的放行项后，在 `SyncStatus.json` 的 `ads.sample_hits` 和 `ads.sample_size` 记录命中数和样本量。对照样本可能与其他上游重叠，包含跟踪域名，只用于观察变化，不能推算实际拦截率。

## 分流优先级和完整性检查

- 微信的 `wx.gtimg.com`、`lbs.gtimg.com` 优先于国内网站的 `gtimg.com`。8 个 Google 子域优先于 YouTube 的 `gvt1.com`、`gvt2.com`。其他同后缀的域名继续沿用原策略。
- Apple、Microsoft 和国内列表不再接管整个 `akadns.net`。Apple 只保留上游标明的 `apple.com.akadns.net`、`icloud.com.akadns.net`、`apple-support.akadns.net` 及其子域。
- `Status.json` 的 `validation.shadowed_domains` 记录被前置后缀规则覆盖的条目。已审核的优先级写在 `policy.json` 的 `reviewed_precedence` 中，未审核的新覆盖会在 Actions 中警告。影响关键分流样例或模块正常请求的冲突会阻止发布。
- 下载时核对 HTTP 响应声明的长度，解析后核对上游提供的条数。Apple 和 China 各自合并主文件和域名文件后计数。CIDR 必须是合法网络地址，IPv6 网段统一输出为 `IP-CIDR6`。残缺或格式错误的输入按组回退。
- 仓库根目录下运行 `python -m unittest test_daily` 可离线验证组合配置、故障回退和恢复。`python sync_all.py` 使用线上数据生成模块和分流，单独运行分流生成器不会执行模块联合检查。

## 自动更新保护与验证

`sync_routing.py` 使用 `git ls-remote` 从 blackmatrix7 和 HaGeZi 的公开仓库取得分支提交，再按提交下载规则文件，避免同一次构建混用不同版本。在线构建需要 Git，读取分支引用不占用 GitHub REST API 配额。不执行上游脚本。

发布前检查语法、分组引用及环路、最终规则、规则次序、远程引用、域名边界、精确重复匹配和保护样例。定时任务由根目录的 `sync_all.py` 统一执行。业务分流与广告域名分别保留最近一次通过校验的本地快照。任一组无法下载、格式异常或规则骤减时，只回退该组，核对摘要并重新校验组合结果。详见[自动更新遇到故障时](../README.md#自动更新遇到故障时)。`Status.json` 记录实际采用的上游提交，根目录 `SyncStatus.json` 记录每组回退原因与持续时间。更新按一次 Git 提交发布；手机对多个文件的获取时机不保证完全同步。

`doubleclick.net` 广告端点是否被拦截取决于本次 HaGeZi LIGHT 名单。路由测试用固定名单覆盖端点被收录和移除两种情况，同时检查精确匹配边界与功能域名保护。

首次本地结果：16 个生成器测试通过；108 个分流样例通过；23 个功能域名保护和 23 个模拟源更新保护场景通过；展开后没有重复的精确匹配条件。状态、各文件摘要和固定输入提交见 `Status.json`。

这些是格式与匹配模拟检查，不是 iPhone 原生导入、真实 DNS/GeoIP、TLS、直播或所有应用版本的实测。任意静态名单都无法保证所有 App 永远不出问题。

## 重建与许可

```sh
python -m unittest discover -s routing -p test_routing.py -v
python routing/sync_routing.py --repository osuphi/shadowrocket-startup-ads
```

业务分类来源为 [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)，修改后的业务规则位于 `lists/`，适用源项目 GPL v2，全文见 `lists/LICENSE`。广告源为 HaGeZi 的 Multi LIGHT，筛选后的派生规则位于 `ads/`，适用 GPL v3，全文见 `ads/LICENSE`。生成器、策略和测试由本项目提供，GPL v3。来源署名保留，各文件已标明筛选修改；完整转换方式和策略以本目录源码为准。

不要上传个人节点、私人订阅地址、证书、账号参数或请求日志到这个公开仓库。
