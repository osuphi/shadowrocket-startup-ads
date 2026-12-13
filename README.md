# Shadowrocket 与 FlClash 分流和开屏去广告

## 下载与导入

三个版本共用原有业务分流和开屏模块。均衡版和增强版另有 10 个海外流媒体及社交策略组。每台设备选一个分流版本即可。已有订阅地址保持兼容版，切换版本时无需更换节点订阅。

| 版本 | 广告过滤方式 | Shadowrocket 远程配置 | FlClash 扩展脚本 |
| --- | --- | --- | --- |
| 兼容版 | 原有 HaGeZi 精选名单，优先保证正常使用 | [复制配置链接](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Precision.conf) | [下载脚本](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing.js) |
| 均衡版 | 在兼容版基础上，增加至少两组来源同时收录的域名，包括没有广告前缀的独立域名 | [复制配置链接](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Balanced.conf) | [下载脚本](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing-Balanced.js) |
| 增强版 | 覆盖均衡版，另选 EasyList 和 AdGuard 的单源广告域名、国内 App 专项端点和多源确认的跟踪主机，误拦风险较高 | [复制配置链接](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/routing/Shadowrocket-Enhanced.conf) | [下载脚本](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing-Enhanced.js) |

每日规则数见 [SyncStatus.json](SyncStatus.json) 的 `ads.profiles`。建议先用均衡版。若登录、支付或播放异常，可切回兼容版对照。规则数不代表实际拦截率。

**iPhone** 在「配置」中添加表内一个远程地址并启用。如果需要去开屏广告，三个版本都可以单独安装同一份 [StartupAds.module](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/StartupAds.module)。切换版本时请核对本地扩展配置、解密和模块状态。详见[手机分流说明](routing/README.md)。

**电脑** 下载所选版本的脚本，按下方步骤应用。当前脚本会定期刷新选定版本的规则集。旧脚本可刷新广告名单。要使用新增策略组，需替换为新版脚本并重新应用。

### 2026-12-14 更新

- 均衡版和增强版新增 Netflix、Disney+、Max、Spotify、Telegram、X / Twitter、Instagram、Facebook、WhatsApp 和 TikTok 策略组。默认跟随「选择节点」，可单独选地区。Shadowrocket 用户请更新远程配置及规则集。
- 新增 AdGuard 广告来源，按来源交叉核对广告网络。对 WPS、美团、OPPO、字节跳动、高德地图、快手、小米、喜马拉雅的候选广告主机进行单独核对。命中明细见 [Profiles.json](routing/Profiles.json) 的 `mobile_matches`。未增加 HTTPS 解密范围。
- 兼容版和开屏模块保持原样。若出现异常，请先切回兼容版，再单独停用开屏模块对照。反馈时请附应用、版本、复现步骤和命中的域名，请勿上传节点、订阅链接或完整请求参数。

### FlClash 电脑分流

1. 在「配置」页打开当前节点订阅的卡片菜单，选择「扩展」。
2. 扩展模式选「脚本」，点「前往配置脚本」，再通过 `+ → 通过文件导入` 选择下载的对应版本 `.js` 文件。已经绑定旧版时，可以用新版文件的全部内容替换原脚本。
3. 返回扩展页选中脚本，点「立即应用」，保持「规则」模式。在「精细分流 · 节点选择」里选一个可用节点。

桌面 v4 按手机配置已校验的规则顺序生成，并自动刷新同一套业务和广告名单。国内直播、通讯、支付、运营商及 Steam 国内下载的规则优先于广告名单。已观察到的 Steam 下载跳转主机 `xz.sycontroller.com` 只按完整域名加入下载组。`push.apple.com` 及其子域优先直连。DNS 和 TUN 由客户端设置管理。

桌面脚本内置 `api.day.app` 规则，命中「精细分流 · Bark」。如果之前的节点报 `SSL UNEXPECTED_EOF`，可在 Bark 组里单独选另一个节点，再打开 [Bark `/ping`](https://api.day.app/ping) 检查。

导入路径以 [FlClash v0.9.2 源码](https://github.com/chen08209/FlClash/blob/v0.9.2/lib/views/config/scripts.dart) 为准。规则集刷新行为见 [Mihomo 规则集合说明](https://wiki.metacubex.one/config/rule-providers/)。

## Shadowrocket 开屏去广告

基于 [fmz200/wool_scripts](https://github.com/fmz200/wool_scripts) 的公开规则生成，保留原作者和贡献者署名，以 GPL-3.0 提供。当前模块修订为 2026-12-13.2。

**[主流 App 覆盖清单](Coverage.md)**：按 8 类审查 78 个常用 App，分别列出已有针对性规则、部分广告接口和待完善项目。当前 61 个具有针对性或部分广告规则，17 个仍待完善。另包含清单外应用；不将应用标签数冒充实机验证数量。

本项目提供独立的 Shadowrocket 模块，叠加在原有分流配置上。没有节点订阅、证书或密码；不会替换你的节点配置。

## 安装模块

复制上表的 `StartupAds.module` 下载地址到 Shadowrocket 的模块页。已经安装同一地址的远程模块时，在模块页更新即可。

如果安装过旧的本地“开屏广告增强”模块，先停用旧版，再启用这份远程模块。分流可使用上方 Precision v3；如果之前导入了内置同一套开屏规则的完整增强 `.conf`，不要再重复叠加同一模块。WLOC 是独立定位模块。

本模块要求 Shadowrocket 2.2.69 或以上。需要对正在使用的配置开启 HTTPS 解密，并使用已在本机安装、完全信任的个人 CA。模块只追加指定主机名，不附带证书，也不会自动开启解密。

已安装并信任的个人 CA 可以复用。本次修订沿用同一订阅地址，只更新现有模块；不需要重新生成证书，也不需要重新导入主配置。哔哩哔哩和知乎使用客户端原生 `http-response-jq` 正文改写；旧客户端若不支持该功能，需要更新客户端。

解密按主机发生，这些主机上的正常请求也可能由客户端在本机解密；仅列出的开屏请求被改写/拒绝。WLOC 的定位域名不在本模块范围内。不能保证所有 App 或所有版本均去除开屏广告，缓存、证书固定和混合响应仍有局限。

### 开屏模块自动更新

1. 仓库里的 GitHub Actions 每天北京时间约 09:23 检查公开上游，筛选、校验并更新模块；也支持手动运行。
2. 在 Shadowrocket“设置 → 模块”中开启“自动后台更新”，间隔可选 1 天，并允许 iOS“后台 App 刷新”。手机会刷新这个固定地址的模块。

两边的调度都不保证准确时刻，iOS 强制结束应用或 GitHub 暂停定时任务会影响更新。安装后可以在 `UpdateStatus.json` 查看上次检查时间、上游日期、规则数和筛选结果。

Shadowrocket 模块与后台更新设置参考 [LOWERTOP 社区手册](https://github.com/LOWERTOP/Shadowrocket/wiki#自动更新)，该文档不是开发商官方文档。GitHub 定时机制参考 [GitHub Actions 官方说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。

## 自动更新遇到故障时

在 Actions 运行摘要或 [SyncStatus.json](SyncStatus.json) 中可以查看各上游的规则数或筛选后的候选数、回退原因和最近一次成功检查时间。现有订阅地址保持不变。

- 定时任务通过 `python sync_all.py` 分别更新开屏模块、业务分类及六个广告来源。微博已并入开屏合集。业务分流的 26 份输入来自同一个提交，任一文件损坏时整组回退。
- 临时下载错误最多尝试三次。遇到 404、格式异常、必要开屏接口缺失，或任一分类比上次发布减少超过一半时，优先使用本仓库上次验证过的对应快照。回退时核对 SHA-256，重新筛选并执行完整校验。
- 第一次回退当天计为第 1 天，按北京时间跨日累计。同一天重跑不会增加天数。恢复后自动清零。到第 3 天仍未恢复时，工作流会先发布通过校验的资源，再由 `python sync_all.py --check-age` 报错提醒维护者检查上游。
- 无可用快照、快照校验失败、误拦截或分流保护测试失败、程序异常均阻止整批发布。桌面端配置从本次通过验证的分流配置生成，所有文件以一次提交发布。

`snapshots/` 只存放生成器使用的公开文本，不要将其中的原始文件导入客户端。开屏合集来自 [fmz200](https://github.com/fmz200/wool_scripts)（[GPL v3](LICENSE)），业务分流来自 [blackmatrix7](https://github.com/blackmatrix7/ios_rule_script)（[GPL v2](routing/lists/LICENSE)），广告域名来自 [HaGeZi](https://github.com/hagezi/dns-blocklists)（[GPL v3](routing/ads/LICENSE)）。快照统一使用 UTF-8 和 LF 换行。五个补充来源只保存筛选后的数据、对照样本或匹配摘要，详见[来源和筛选方式](routing/README.md#多源广告筛选)。

## 同步范围

### 2026-12-13.2 规则兼容性更新

- 已经订阅的 Shadowrocket 用户更新远程分流配置和开屏模块即可。使用本地导入脚本的 FlClash 用户需替换 [Desktop-Routing.js](desktop/Desktop-Routing.js) 并重新应用，才能同步新的分流顺序。
- 12306 的广告接口交给模块按路径改写，分流列表放行 `ad.12306.cn`。联合检查覆盖模块的解密主机及正常请求样例。若上游新增的整域封锁会抢先拦截这些请求，本次发布将停止。
- 收紧 75 条路径和参数匹配，增加 CSDN 的两个开屏广告接口。瑞幸和什么值得买只在识别到成功响应和对应广告字段时处理。快手侧栏、QQ 音乐的任意主机匹配、航旅纵横的通用网关仍未采用。
- 新增 CSDN 的两个解密主机 `app-gw.csdn.net` 和 `gw.csdn.net`。客户端可能解密这两个主机上的其他 HTTPS 请求，模块仅拒绝上述广告接口。未在 iPhone 上做实机验证。

### 2026-11-11.2：分类扩充

本次从 108 条扩展到初次生成的 163 条：49 条 URL 重写、11 条原生 jq 正文改写、88 条本地映射、15 条广告专用主机精确规则。主机级规则只使用 DOMAIN，不使用域名后缀、关键词或 IP 批量拦截；这些广告主机不新增 HTTPS 解密。规则总数和标签数会随上游变化，不代表拦截率。

- 视频/社区：补充腾讯视频广告专用主机、爱奇艺和优酷明确广告字段、小红书启动广告配置、豆瓣、百度贴吧；保留此前哔哩哔哩、斗鱼、微博、知乎的专门处理。
- 购物/外卖：补充京东 start 响应、淘宝专属 splash 接口、什么值得买启动页、美团及外卖的 openscreen/startpicture、唯品会、苏宁、转转、网易考拉；保留普通商品视频、订单、支付、个人资料和 loadInfo。
- 音乐/生活：补充网易云广告 API、酷狗/酷我/喜马拉雅的明确广告专用主机、墨迹开屏广告主机、瑞幸广告接口、肯德基广告素材；歌曲播放、音乐下载和普通天气接口不加入。
- 出行/工具：补充 12306 广告响应、联通开屏分支、天翼云盘开屏横幅、有道词典启动推荐、票星球、易校园等。
- 纠正旧标签：一淘 MTop 请求不再当作淘宝主 App 覆盖；现在淘宝使用自己独立的 splash 请求。

源码、合成响应和已知 URL 检查仍不等于 iPhone 实测。163 条规则中有些处理明确的其他广告接口或广告专用主机，不只开屏；已在覆盖清单注明。尚未完成可靠适配的应用没有强行用普通配置、消息、支付或播放接口凑数。

每日同时刷新 Coverage.md / Coverage.json，并列出尚未采用的上游启动/开屏候选。针对事先审核的 64 个源应用标签、267 个有限主机名，新增的简单开屏请求可在通过既有检查后自动纳入；不再只限于已经有种子规则的应用。未知主机、脚本、正文表达式和混合路径不自动启用，继续留待审阅。这个数字是审核范围，不是当前实际解密范围。

初次构建仍有 17 个常用 App 待完善，原因见清单，包括协议/混合接口限制以及中国广电已知 VPN 兼容问题。自动任务不保证能自行理解新私有协议，也不承诺去掉所有 App 的所有广告。

### 2026-11-11.1：四个 App 专项修订

初始版本含 104 条规则，但缺少哔哩哔哩、斗鱼、微博的开屏处理，知乎仅返回空响应，覆盖与兼容性不足。2026-11-11.1 修订改为 108 条，包含 102 个上游 App 标签、127 个精确主机名。标签不等于所有当前 App 版本已经实测。

本次重点修订：

- 哔哩哔哩：仅匹配 `app.bilibili.com/x/v2/splash/` 下的 list、show、event/list2，保留响应状态及其他字段，仅清空开屏展示数组。普通视频、直播、账号和会员接口不匹配。
- 斗鱼：仅匹配 `rtbapi.douyucdn.cn/japi/sign/app/getinfo` 并返回空 JSON；不恢复整域拦截，不处理直播清晰度、播放或检查更新接口。
- 微博：从 `blockAds.srmodule` 合集中筛选两个开屏端点 bootpreload 和 bootrealtime。普通消息、推送、信息流、日志和整域封禁规则不加入。
- 知乎：已有 launch_v2 和 real_time_launch_v2 改为保留响应结构，仅将 `img_play_duration`、`launch_timeout` 清零；嵌套 JSON 字符串保持字符串类型。普通推荐流、答案、账号及云配置不处理。

这些是针对上游已知接口的修订，不是对所有当前 App 版本的实测保证。缓存广告、实际使用其他接口、证书固定或客户端未成功改写时，仍可能显示开屏。不能据此声称所有广告已经消失。

- 已逐项审阅的规则按收窄后的版本保留，避免重新加入腾讯新闻普通配置、知乎普通内容等混合接口。
- 自动接收已审阅应用、已审阅主机上的明确新开屏接口；保留上游支持的拒绝、空文本/空 JSON 或透明小图响应。
- 未经预先审核的主机、新应用、混合业务路径、初始化/DNS/账户接口、远程执行脚本、正文/请求头改写等不自动加入，留待明确审阅。正文改写属于人工加入、固定白名单的原生 jq 表达式；不会自动执行任意新上游表达式。
- 检查正常登录、用户资料、订单、支付和 WLOC 路径不被捕获。遇到可恢复的上游故障时，使用通过完整性检查的历史快照重新构建。无可用快照或组合验证失败时停止发布。
- 上游退休的旧开屏路径会记录在状态中，不会因此阻止其他正常规则更新。

这能减少日常名单维护，但不承诺永远免维护。上游格式变化、客户端语法变化、新应用或新主机仍可能需要调整。

## 运行方式

工作流使用 GitHub 自带的临时令牌，仅授予当前仓库内容写入权限，不需要填写个人密码或 Token。Python 只解析公开文本，不执行上游脚本。两个 GitHub 官方 Action 均固定到已核对的提交摘要。

本地维护者可以运行：

```sh
REQUIRE_JQ=1 python -m unittest -v test_sync.py test_focus_apps.py test_mainstream.py
python sync_module.py --repository OWNER/REPOSITORY --branch main
```

`reviewed_rules.json` 保存审阅过的原规则、收窄输出和允许的主机范围；`sync_module.py` 是可编辑生成器，`StartupAds.module` 是生成结果。源代码、模块和许可证随仓库提供。

发布环境必须提供 jq，并真正执行全部正文转换夹具：只处理已审核广告字段，保护正常字段、响应结构、异常输入和嵌套 JSON 字符串。请求样例保存在 `reviewed_rules.json` 中，最新校验数量见 `UpdateStatus.json`。任一检查失败不会发布本次新模块。本地缺少 jq 时会明确跳过三项表达式执行测试；云端发布要求全部执行，不允许跳过。

云端会定期检查公开规则，但“检查成功”不等于“规则有新增”。状态中的 `module_changed`、`module_sha256` 和 `revision` 可用于区分；若上游没变化或变动超出审核范围，输出可以保持不变。手机自动后台更新需要另外开启，且 iOS/GitHub 调度可能延迟。

## 排查与恢复

App 异常时先停用本模块，保留原分流配置即可。要停止自动同步，可在 GitHub Actions 禁用工作流；手机端也可单独停用模块更新。

本项目未在 iPhone 上逐 App 实测，也未承诺原生导入、TLS 和所有真实定时更新成功。发布者应先确认第一次 Actions 执行成功，再在手机导入。

## 许可

GNU GPL v3，见 `LICENSE`。原作者 fmz200 及贡献者；本项目是筛选与自动生成的修改版，不是原完整合集。无担保。
