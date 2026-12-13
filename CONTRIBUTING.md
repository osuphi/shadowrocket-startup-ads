# 反馈与维护指南

[返回首页](README.md) · [应用清单](Coverage.md) · [规则筛选](routing/README.md#多源广告筛选) · [工作流](.github/workflows/sync.yml)

## 反馈问题

请先在 [Issues](https://github.com/osuphi/shadowrocket-startup-ads/issues) 搜索已有反馈。报告广告漏拦、正常功能误拦或分流异常时，可以复制这份清单。

```text
系统和客户端版本
应用名称和版本
使用的分流版本，是否启用开屏模块
如何重现，预期结果和实际结果
只停用模块后的结果
保持节点不变，切回兼容版或原配置后的结果
命中的域名和策略组（如能确认）
```

请勿上传节点、订阅地址、证书、密码、Cookie、令牌、完整请求参数或未经处理的日志。可以只写域名和去掉标识符的路径。如果问题涉及登录或支付，请用现象描述代替账户截图。

## 改哪个文件

| 任务 | 维护入口 | 生成结果 |
| --- | --- | --- |
| 审核开屏接口、正常请求或正文改写 | [reviewed_rules.json](reviewed_rules.json)、[sync_module.py](sync_module.py) | [StartupAds.module](StartupAds.module)、[UpdateStatus.json](UpdateStatus.json) |
| 调整应用分类、覆盖说明或清单排版 | [coverage_catalog.json](coverage_catalog.json)、`sync_module.py` 的 `coverage_markdown` | [Coverage.md](Coverage.md)、[Coverage.json](Coverage.json) |
| 修改基础分流和兼容版 | [routing/policy.json](routing/policy.json)、[sync_routing.py](routing/sync_routing.py) | [兼容版配置](routing/Shadowrocket-Precision.conf)、[分流状态](routing/Status.json) |
| 修改均衡版和增强版 | [extended_policy.json](routing/extended_policy.json)、[ad_profiles.py](routing/ad_profiles.py) | [各版本来源明细](routing/Profiles.json)、[广告名单](routing/ads/) |
| 调整桌面扩展 | [routing-template.js](desktop/routing-template.js)、[generate.py](desktop/generate.py) | [三份桌面脚本](desktop/) |

直接编辑生成文件的修改会在下次同步时丢失。调整规则时，请附一个应该命中的样例和一个需要放行的相似样例。

- 开屏规则只在已审核的应用和主机范围内自动接收符合条件的简单路径。新主机、混合业务接口和原生 jq 改写需要人工审核。程序不会执行上游脚本。
- 只影响新增广告名单的例外，写入 `routing/policy.json` 的 `extra_ad_exceptions` 并说明理由。若兼容版已经误拦，检查 `protected_suffixes` 并补充保护样例。
- 路由按先后顺序生效。`routing/Status.json` 的 `validation.shadowed_domains` 记录被前置规则覆盖的域名。已核对的顺序见 `reviewed_precedence`。影响关键样例或开屏模块正常请求的冲突会阻止发布。

## 本地测试

在仓库根目录运行。云端使用 Python 3.12、Node.js、Git 和 jq。以下命令读取仓库内的测试数据，不需要个人订阅。

```sh
python -m unittest -v test_sync.py test_focus_apps.py test_mainstream.py
python -m unittest discover -s routing -p test_routing.py -v
python -m unittest -v test_daily.py test_profiles.py
node desktop/test-profiles.cjs
```

本机缺少 jq 时，部分正文改写测试会跳过。要与发布环境保持一致，请安装 jq，并在运行第一条命令前设置环境变量 `REQUIRE_JQ=1`。PowerShell 可用 `$env:REQUIRE_JQ = "1"`，Bash 可用 `export REQUIRE_JQ=1`。

## 完整重建

以下命令会联网并改写工作区的生成文件。请先保存本地改动。若维护自己的副本，把仓库名换成自己的 `OWNER/REPOSITORY`，并确认分支与规则引用地址一致。

```sh
python sync_all.py --repository osuphi/shadowrocket-startup-ads --branch main
python -m desktop.generate
python -m desktop.generate --config routing/Shadowrocket-Balanced.conf --output desktop/Desktop-Routing-Balanced.js
python -m desktop.generate --config routing/Shadowrocket-Enhanced.conf --output desktop/Desktop-Routing-Enhanced.js
node desktop/test-profiles.cjs
python sync_all.py --check-age
git diff --stat
git diff --check
```

`sync_all.py` 在临时目录内构建开屏模块、业务名单及三个版本的配置，联合校验通过后才写回。只运行单个生成器无法覆盖全部检查。桌面脚本需要在分流配置生成后重建。

## 同步与回退

[GitHub Actions](https://github.com/osuphi/shadowrocket-startup-ads/actions/workflows/sync.yml) 每天北京时间约 09:23 运行，也可手动触发。分支验证不发布。默认分支用 GitHub 临时令牌一次提交校验过的文件，无需提供个人令牌。定时任务可能延迟，详见 [GitHub 定时事件说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。

[同步状态](SyncStatus.json) 分别记录开屏模块、业务分流和六个广告来源。读取 Git 仓库来源时，程序先确定提交，再下载同一版本的文件。业务分流的 26 份输入一起检查和回退。

| 现象 | 如何判断 |
| --- | --- |
| `state` 为 `fresh` | 本次来源通过校验。规则内容可能与上次相同 |
| `state` 为 `fallback` | 查看 `reason` 和 `last_success_utc`。程序已核对上次快照的 SHA-256，并用它重新构建 |
| 只有最后的 `--check-age` 失败 | 某来源按北京时间连续回退至少 3 天。请检查实际发布提交，前面的校验和发布可能已完成 |
| 快照损坏或联合校验失败 | 本次生成结果不会自动发布。先修复输入或冲突，再重新运行 |

临时下载错误最多尝试三次。格式异常、关键分区缺失或数量骤减会触发相应来源的校验。回退首日计为第 1 天，同一天重跑不累加，恢复后清零。`snapshots/` 供构建和恢复使用，请勿直接导入客户端。

### 怎样看覆盖变化

- [模块状态](UpdateStatus.json) 中的 `revision`、`module_changed` 和 `module_sha256` 可用来判断模块内容有没有更新。
- [分流明细](routing/Profiles.json) 分别列出均衡版和增强版新增主机、来源、后缀和专项主机命中情况。合并子域后，规则数减少也可能覆盖更多请求。
- 每次同步从 AdGuard 文件未参与投票的域名中，按 SHA-256 固定抽取约 1/32，排除可识别的放行项。`SyncStatus.json` 的 `ads.sample_size` 和 `ads.sample_hits` 记录样本量与命中数。样本可能和其他来源重叠，不能据此推算手机上的实际拦截率。

## 来源与许可

- 生成器、策略和测试采用 [GPL v3](LICENSE)。开屏模块基于 [fmz200/wool_scripts](https://github.com/fmz200/wool_scripts) 的公开规则筛选与修改，保留原作者及贡献者署名。
- 业务规则来自 [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)，经筛选、合并和格式转换，适用 [GPL v2](routing/lists/LICENSE)。
- 广告规则来自 [HaGeZi Multi LIGHT](https://github.com/hagezi/dns-blocklists#light)、[EasyList 与 EasyList China](https://easylist.to/pages/licence.html) 和 [AdGuard DNS filter](https://github.com/AdguardTeam/AdGuardSDNSFilter/blob/master/LICENSE)，经筛选、去重和转换，适用 [GPL v3](routing/ads/LICENSE)。感谢 The EasyList authors 和 EasyList China 贡献者。
- [Peter Lowe](https://pgl.yoyo.org/adservers/) 与 [乘风](https://github.com/xinggsf/Adblock-Plus-Rule) 只用于交叉核对。各补充来源的地址和输入摘要保存在 [snapshots](snapshots/) 中。
