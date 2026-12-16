# 更新记录

[返回首页](README.md) · [同步状态](SyncStatus.json) · [全部提交](https://github.com/osuphi/shadowrocket-startup-ads/commits/main/)

这里记录会影响安装、分流和广告处理方式的变更。每天自动更新的域名明细见[规则来源报告](routing/Profiles.json)。

## 2026-12-16

**开屏模块 2026-12-16.1** · [按应用查看范围](Coverage.md) · [核对新增解密主机](docs/module.md#这次更新会影响哪些请求)

- 模块从 165 条增至 194 条。新增 AcFun、米家、财联社、芒果 TV 等 22 款应用的规则，补充腾讯新闻、酷狗音乐、Keep 和看东方（百视 TV）已有规则。
- 京东、去哪儿等 6 个接口允许广告参数调整顺序。出现重复选择参数时放行，避免把普通业务请求识别成广告。
- 快递100、粉笔、朴朴超市等使用本地响应改写，模块不加载远程脚本。新增 23 个 HTTPS 解密主机，更新前请核对范围。
- 直接刷新原模块即可。三个版本的分流配置、规则集和 FlClash 脚本无需更换。以上为规则核对与模拟请求结果，未逐款真机验证。

## 2026-12-14

**均衡版和增强版扩充服务分组与广告来源** · [PR #7](https://github.com/osuphi/shadowrocket-startup-ads/pull/7)

- 新增 Netflix、Disney+、Max、Spotify、Telegram、X / Twitter、Instagram、Facebook、WhatsApp 和 TikTok 策略组，默认跟随「选择节点」。
- 接入 AdGuard 自有广告服务器分区。符合来源和保护条件的独立广告网络可按后缀拦截。新增国内 App 专项主机核对和覆盖抽样。
- 兼容版与开屏模块沿用原配置。Shadowrocket 用户刷新远程配置和规则集即可。FlClash 用户需要替换脚本，才能使用新增策略组。

## 2026-12-13

**分流版本与广告筛选** · [PR #5](https://github.com/osuphi/shadowrocket-startup-ads/pull/5) · [PR #6](https://github.com/osuphi/shadowrocket-startup-ads/pull/6)

- 新增均衡版与增强版，原 `Shadowrocket-Precision.conf` 地址继续提供兼容版。三个版本分别更新。
- 以完整域名交叉核对来源。独立域名和随机名称可以入选。默认精确匹配，保留登录、支付、通讯、开屏模块和分流保护。

**开屏模块 2026-12-13.2 与异常回退** · [PR #3](https://github.com/osuphi/shadowrocket-startup-ads/pull/3) · [PR #4](https://github.com/osuphi/shadowrocket-startup-ads/pull/4)

- 12306 广告接口由模块按路径处理，分流放行 `ad.12306.cn`。增加开屏请求和分流规则的联合检查。
- 收紧 75 条路径或参数匹配。瑞幸和什么值得买仅处理成功响应中的目标字段。新增 CSDN 两个开屏接口及对应解密主机 `app-gw.csdn.net`、`gw.csdn.net`。
- 按来源保存和校验快照，允许暂时失效的来源独立回退。微博开屏接口并入合集来源。

## 2026-11-11

**模块 2026-11-11.2**

- 扩充视频、购物、外卖、音乐、出行和工具应用的规则。分开标注开屏接口与广告专用主机，修正一淘和淘宝的归类。
- 开始生成应用覆盖清单，在已审核的主机范围内接收符合条件的简单开屏路径。

**模块 2026-11-11.1**

- 哔哩哔哩清理指定开屏接口的展示数组。知乎保留响应结构并调整开屏时长字段。
- 斗鱼只匹配指定开屏路径。微博只处理 `bootpreload` 和 `bootrealtime`，保留普通消息和推送。
