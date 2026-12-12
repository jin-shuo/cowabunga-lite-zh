# Cowabunga Lite Windows 简体中文补丁

[English](README.en.md) · **简体中文**

给 [Cowabunga Lite](https://github.com/Avangelista/CowabungaLiteUniversal) 做的**简体中文版**：
界面里 183 处英文 → 中文，附同源汉化脚本，可一键还原。

## 下载即用版

**[⬇ Cowabunga Lite 中文版 1.0.2.zip](https://github.com/jin-shuo/cowabunga-lite-zh/releases/latest)**
（约 29 MB，Windows x64）

解压后双击 `CowabungaLite.exe` 即可，**不需要装 Python**。包内附：

- `原版备份\CowabungaLite_英文原版.exe` —— 想回英文，改名覆盖即可
- `工具\汉化.py` —— 汉化脚本本体
- `读我.txt` —— 目录说明与已知残留

分发的是 GPL-3.0 程序的修改版本，来源、修改范围、复现方式见 **[NOTICE.md](NOTICE.md)**。

## 为什么不是"语言包"

这程序本身留了 i18n 接口（`QTranslator::load` + `:/i18n/` + `installTranslator`），
但目录字符串写成了 Qt 资源路径 `:/i18n/`，而程序里从来没有打包过 `.qm` 资源——
**这条翻译通路从写下的那天起就是死的**。作者也从未发布过任何语言包。

所以走第二条路：这程序的界面文字全部以 UTF-8 明文躺在 exe 的 `.rdata` 里，
直接就地替换即可。

## 做法

| 情况 | 处理方式 |
|---|---|
| 中文比英文短（绝大多数） | 原地覆写，余下字节补 `0x00` |
| 中文比英文长（`Apply` `Theme` `Phone` `Sure?` `Done!` 这 5 个短词） | 把最长的一段对话中文缩短，腾出连续空白区 → 在新位置写入 → 改掉代码里 6 处指向它的 `lea reg,[rip+disp32]` 偏移 |

因为**文件长度、节表、指针表全都不动**，所以不需要重编译，也不会破坏 PE 结构。
总共 **177 条**就地替换 + **6 处**搬家改指针。

## 用法

把 `汉化.py` 放进 Cowabunga Lite 的文件夹（和 `CowabungaLite.exe` 同级），然后：

```bash
python 汉化.py            # 汉化（首次自动备份 CowabungaLite.exe.bak）
python 汉化.py --check    # 只体检，列出未匹配/超长的词条，不写文件
python 汉化.py --restore  # 还原英文原版
```

要求 Python 3.8+，零第三方依赖。没装 Python 也可以：把 `CowabungaLite.exe.bak`
改名成 `CowabungaLite.exe` 就还原了。

脚本可以重复运行（每次都以 `.bak` 为基准），不会越改越乱。

## 效果

| 状态栏页 | 内部选项页 |
|---|---|
| ![状态栏](screenshots/status-bar.png) | ![内部选项](screenshots/internal-options.png) |

## 仍然保留英文的地方

- `VPN`、`GPRS / 4G / LTE / 5G` 这类网络制式枚举——翻了反而看不懂
- `Cowabunga Lite` 程序名、设备名、路径与 URL
- `Theme` 在文件里有一个无引用的重复副本，不影响界面

## 常见错误

**`Restore Failed (Error Code 211)` / `Find My iPhone must be disabled before restoring`**

这不是汉化补丁的问题，也不是程序 bug，而是 iOS 的还原前置条件：只要「查找我的 iPhone」
（激活锁）开着，iOS 就拒绝任何备份还原。

解决：手机上 `设置 → 顶部 Apple ID 头像 → 查找 → 查找我的 iPhone` 关闭（需要 Apple ID 密码）。
若开了「失窃设备保护」，关闭可能要求等 1 小时或身处常用地点附近。关掉后回到程序重按「应用更改」，
成功后建议再把「查找我的 iPhone」打开——关闭期间激活锁是无效的，别在这段时间丢手机。

> 这类报错由 Windows 的 MobileDevice 框架原文吐出，不属于程序自身的界面文案，
> 所以汉化包不会翻译它。

**标题是「错误」红叉、正文却写 `Restore Successful.` —— 这是成功**

程序把自带的命令行工具 `idevicebackup2.exe` 的输出直接贴进弹窗，而套用的却是错误样式
（标题 + 红叉图标）。判断成败看**正文**，不看标题和图标。

正文这两行来自 `idevicebackup2.exe`，不在本补丁的覆盖范围内：
故意不去改它——那是程序用来判断还原结果的输出，动它有把「成功」误判成「失败」的风险。

## 副作用与风险

- 只改界面文本，不碰任何功能逻辑、参数名或 plist 键名。
- 改过的 exe 与原版**字节不同**（1.68 MB 里约 6 KB），若你所在环境有基于哈希的
  完整性校验/杀软白名单，需要重新放行。程序本身没有数字签名。
- 这工具会往手机上写系统偏好（运营商名、状态栏、监管模式等），
  **操作前请先做加密备份**。它在 iOS 高版本上的兼容性没有保证。

## 词条维护

全部译文集中在 `汉化.py` 的 `T` 字典里，键是界面上的英文原文。
想改哪句直接改值即可；脚本会逐条核对字节数，超长的会列出来而不是写坏文件。

> 注意：译文长度必须 ≤ 原文的**字节**数（一个汉字 3 字节）。
> 想翻译放不下的短词，把词条移进 `R` 字典（搬家通道），那条不受长度限制。

## 许可

本分发包整体按 **GNU GPL v3.0** 分发（全文见 [LICENSE](LICENSE)），因为其中包含
上游 GPL-3.0 程序的修改二进制。`汉化.py` 与文档为本仓库作者原创，以 MIT 授权，
与 GPL-3.0 兼容。

上游：**Cowabunga Lite for Windows 1.0.2**，来自
[Avangelista/CowabungaLiteUniversal](https://github.com/Avangelista/CowabungaLiteUniversal)（tag `1.0.2`）；
原始 macOS 版由 [leminlimez](https://github.com/leminlimez) 开发。修改范围、日期与复现方式见
[NOTICE.md](NOTICE.md)。本分发包与上游作者无隶属关系，未经其背书。
