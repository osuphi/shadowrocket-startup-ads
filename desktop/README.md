# FlClash 桌面分流

[返回首页](../README.md) · [手机分流](../routing/README.md) · [更新记录](../CHANGELOG.md)

脚本挂在已有节点订阅上运行。它会替换生效的路由规则，添加以「精细分流 · 」开头的策略组，保留原有节点、订阅提供者、DNS 和 TUN 设置。原订阅中自定义的路由规则不会自动合并。

## 下载脚本

| 版本 | 下载 | 选择建议 |
| --- | --- | --- |
| 兼容版 | [Desktop-Routing.js](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing.js) | 优先保证日常功能，排查误拦时也可以用它对照 |
| 均衡版 | [Desktop-Routing-Balanced.js](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing-Balanced.js) | 推荐起点，含独立流媒体和社交策略组 |
| 增强版 | [Desktop-Routing-Enhanced.js](https://raw.githubusercontent.com/osuphi/shadowrocket-startup-ads/main/desktop/Desktop-Routing-Enhanced.js) | 广告覆盖更广，误拦风险也更高 |

如果浏览器直接显示代码，右键上面的链接，选择「链接另存为」。确认文件以 `.js` 结尾。`routing-template.js` 是构建模板，请使用表中的成品。

## 首次应用

1. 确认当前订阅有可用节点。如果已经使用其他扩展脚本，先保存原脚本，方便恢复。
2. 在「配置」页打开当前订阅的卡片菜单，选择「扩展」。
3. 选择「脚本」→「前往配置脚本」→「+」→「通过文件导入」，选中下载的文件。
4. 返回扩展页，选中刚导入的脚本并点击「立即应用」。保持「规则」模式。
5. 打开「精细分流 · 节点选择」，选一个可用节点。确认能看到「精细分流 · 拦截广告」，并检查远程规则集是否已加载。

步骤参考 [FlClash v0.9.2 的脚本管理页面](https://github.com/concord-net/FlClash/blob/v0.9.2/lib/views/config/scripts.dart)。不同版本的菜单名称可能略有差异。

## 常用设置

- **Steam 下载慢**时，先检查「Steam 登录/下载」是否直连。商店和社区使用另一个策略组。
- **想单独切换流媒体地区**时，在均衡版或增强版里打开对应服务组。若订阅没有可用的地区节点，先检查「节点选择」。
- **Bark 报连接错误**时，在「精细分流 · Bark」里切换节点，再访问 [Bark 连通性检查](https://api.day.app/ping)。
- **没有新策略组**时，检查是否仍在使用兼容版或旧脚本。开屏模块属于 Shadowrocket，桌面脚本只处理分流和域名拦截。

## 更新与恢复

脚本为[远程规则集](https://wiki.metacubex.one/config/rule-providers/)设置了 86,400 秒刷新间隔。电脑休眠、客户端未运行或网络异常都可能延迟刷新。

| 目标 | 操作 |
| --- | --- |
| 更新已订阅的域名名单 | 等待规则集刷新，或在客户端手动刷新 |
| 切换版本、获得新策略组或调整后的规则顺序 | 下载新版脚本，替换旧脚本并重新应用 |
| 恢复原来的分流 | 停用本脚本或选回之前的脚本，重新应用原订阅 |

如需[反馈问题](https://github.com/osuphi/shadowrocket-startup-ads/issues/new)，请提供客户端版本、脚本文件名、异常服务和命中的策略组。发截图前遮住节点名称和订阅信息。
