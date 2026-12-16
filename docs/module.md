# Shadowrocket 开屏模块

[返回首页](../README.md) · [按 App 查规则](../Coverage.md) · [手机分流](../routing/README.md)

已有分流配置可以保留。复制下面的地址，在 Shadowrocket 的「模块」页添加。三个分流版本共用同一地址，FlClash 不加载此文件。

```text
https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/StartupAds.module
```

## 安装前先确认

- **只做域名拦截**可以直接使用[分流配置](../routing/README.md)，无需证书。
- **需要按网址或响应内容去广告**时，先在[应用清单](../Coverage.md)里找到目标 App。部分 App 只处理指定接口，缓存广告可能仍会展示。
- 模块使用 `Map Local` 和 `http-response-jq` 等功能。请使用 Shadowrocket 2.2.69 或更新版本。若提示不支持正文改写，请先更新客户端。[查看版本记录](https://apps.apple.com/us/app/shadowrocket/id932747118)

> [!WARNING]
> HTTPS 解密以主机为单位。即使模块只改写一个广告接口，同一主机上的正常请求也可能被本机客户端解密。请先检查[模块末尾的主机列表](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/StartupAds.module)。如不接受这个范围，可以跳过模块，继续使用分流。

## 这次更新会影响哪些请求

从 2026-12-13.2 更新到 2026-12-16.1 时，直接刷新原模块即可。三个分流版本共用此模块。

- 芒果 TV、蜻蜓 FM 和酷狗音乐新增的 4 条规则只匹配指定广告域名，无需为这 4 条规则开启 HTTPS 解密。
- 米家仅处理两个开屏横幅接口，快递100 的物流接口只删除顶层 `adsplash` 字段。朴朴超市仅过滤 6 个广告位，粉笔仅过滤启动列表里同时带数字起止时间的条目。粉笔的限时活动也可能被隐藏。
- 这次新增 23 个 HTTPS 解密主机。使用米家、山姆或快递100 时，建议更新后检查设备控制、会员页和物流查询。如有异常，先停用模块对照。

<details>
<summary>查看这次新增的 23 个解密主机</summary>

```text
api-new.app.acfun.cn
api-sams.walmartmobile.cn
api.gotokeep.com
api.laifeng.com
api3.cls.cn
bp-api.bestv.cn
capi.mwee.cn
cdn.kuaidi100.com
channel.beitaichufang.com
client.tujia.com
daoyu.sdo.com
fastbuyer.zbj.com
home.mi.com
ih2.ireader.com
j1.pupuapi.com
lawsonapi.yorentown.com
mea.meitudata.com
open3.vistastory.com
oss.umetrip.com
p.kuaidi100.com
service.busi.inke.cn
service.iciba.com
tiku.fenbi.com
```

</details>

## 安装模块

1. 先确认原配置下的登录、支付和播放正常。若已安装同名本地模块，或旧配置内置了相同规则，先停用重复项。
2. 在 Shadowrocket 的「模块」页添加远程模块，粘贴上方地址。已经使用该地址时，直接更新原模块。
3. 在**当前使用的配置**里检查「HTTPS 解密」。使用远程配置时，建议先为它创建本地「扩展配置」，把证书和个人设置留在本机，避免被远程更新覆盖。
4. 已有自己生成且已完全信任的 CA 时可以复用。首次使用时，在本机生成并安装个人 CA，核对证书名称，再按 [Apple 的证书信任说明](https://support.apple.com/zh-cn/102390)完成设置。仅安装描述文件不会自动开启完全信任。
5. 在当前配置中开启 HTTPS 解密并启用模块。重新打开目标 App，再试一次登录、播放或下单页面，检查正常功能。

请勿安装他人提供的根证书，也不要分享证书私钥或密码。项目不提供证书，模块不会自动打开解密开关。菜单名称可能随版本变化，可参考 [Shadowrocket 社区手册](https://github.com/LOWERTOP/Shadowrocket/wiki)。

## 为什么还会有广告

| 现象 | 先检查什么 |
| --- | --- |
| 换了分流版本后模块失效 | 新配置是否处于使用状态，本地扩展、模块和 HTTPS 解密是否仍启用 |
| 只有一个 App 仍显示开屏 | 在[应用清单](../Coverage.md)查看处理范围。应用可能改了接口，或仍在使用已缓存的素材 |
| 出现证书错误或无法联网 | 先停用模块复测。若仍异常，恢复此前的解密设置。某些 App 会校验证书，无需扩大解密范围 |
| 模块更新后没有变化 | 查看[模块状态](../UpdateStatus.json)中的 `revision` 和 `module_changed`。同步成功时规则也可能保持原样 |

例如，12306 的广告和其他请求可能使用同一主机。分流允许连接 `ad.12306.cn`，模块再处理指定的广告列表请求。看到该域名直连，不能单凭这一点判断去广告失效。

## 更新与停用

在「设置 → 模块」中开启自动后台更新，可选择每天检查一次，并允许 iOS 后台 App 刷新。更新远程配置后仍需单独检查模块更新。

要恢复原状，先停用本模块。如果解密仅用于这个模块，再恢复原先的解密与证书信任设置。其他模块也可能使用同一证书，移除前请先确认用途。
