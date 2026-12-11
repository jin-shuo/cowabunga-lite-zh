# -*- coding: utf-8 -*-
"""Cowabunga Lite Windows 1.0.2 汉化补丁

原理
----
1. 程序所有界面文字都以 UTF-8 明文存放在 exe 的只读数据区（.rdata）里，
   本脚本就地替换成中文；译文比原文短时，余下字节补 0。
   不改文件长度、不动指针，最安全。
2. 少数极短单词（Apply / Theme / Phone / Sure? / Done!）中文比原文长，
   没法就地写。脚本把它们搬进「腾出来的空白区」，
   再把代码里的 lea 引用（x86-64 RIP 相对寻址）指过去。原文保留兜底。
3. 首次运行自动备份为 CowabungaLite.exe.bak，可随时 --restore 还原。

用法（把本脚本放进 Cowabunga Lite 文件夹再运行）
    python 汉化.py            就地汉化
    python 汉化.py --check     只检查，不写文件
    python 汉化.py --restore   还原英文原版
"""
import os
import struct
import sys

EXE = "CowabungaLite.exe"

# ── 就地替换表：英文原文 -> 中文（译文不得超过原文字节数，脚本自动核对）──
T = {
    # 侧边栏
    "    Home": "  首页",
    "    Explore": "  探索",
    "    Location Simulation": "  位置模拟",
    "    Icon Theming": "  图标主题",
    "    Status Bar": "  状态栏",
    "    Control Center": "  控制中心",
    "    Springboard Options": "  主屏幕选项",
    "    Internal Options": "  内部选项",
    "    Setup Options": "  设置选项",
    "    Apply": "  应用",

    # 页面标题
    "Explore": "探索",
    "Location Simulation": "位置模拟",
    "Icon Theming": "图标主题",
    "Status Bar": "状态栏",
    "Control Center": "控制中心",
    "Springboard Options": "主屏幕选项",
    "Internal Options": "内部选项",
    "Setup Options": "设置选项",
    "Unknown": "未知",
    "Unknown Tweak": "未知修改",

    # 首页
    "No Device": "无设备",
    "Please connect a device.": "请连接设备。",
    "  Star the Project on GitHub": "  在 GitHub 上点星",
    "  Join the Discord": "  加入 Discord",
    "Additional Thanks": "特别致谢",
    "Main Windows Developer, Backup Generator, App Getter": "Windows 版开发者、备份与下载器",
    "Main Mac Developer, Cowabunga MDC Developer": "macOS 版开发者、MDC 开发者",
    "Cowabunga Lite Windows - Version 1.0.2": "Cowabunga Lite Windows 版 · 1.0.2",
    '<a style="text-decoration:none; color: white" href="#">Version</a>':
        '<a style="text-decoration:none; color: white" href="#">版本</a>',
    ' <span style="color: #ffff00;">Supported, YMMV.</span></a>':
        ' <span style="color: #ffff00;">可能支持</span></a>',
    ' <span style="color: #32d74b;">Supported!</span></a>':
        ' <span style="color: #32d74b;">支持！</span></a>',
    ' <span style="color: #ff453a;">Not Supported.</span></a>':
        ' <span style="color: #ff453a;">不支持。</span></a>',

    # 探索页 / 位置模拟
    "Start Location Simulation": "开始位置模拟",
    "Latitude": "纬度",
    "Longitude": "经度",
    "Set Location": "设置位置",
    "Reset Location": "重置位置",
    "Modify": "修改",
    "Import Theme:": "导入主题:",
    "Customize Individual Apps": "自定义单个应用",
    "Hide/Show All App Names": "隐藏/显示应用名",
    'Toggle All "Border"': '全部切换边框',
    'Toggle All "Add to Device"': '全部切换加入设备',
    "Select Folder": "选择目录",
    "Select File": "选择",
    "Select Zip File": "选择压缩包",
    "App Icons (*.PNG)": "图标 (*.PNG)",
    "Zip Files (*.zip)": "压缩包 (*.zip)",
    "Download": "下载",
    "Downloading:": "下载中：",
    "Downloading...": "下载中…",
    "Loading...": "加载中",
    "Unavailable": "不可用",
    "No themes. Import one, or visit the Explore page.": "暂无主题，请导入或去探索页。",
    "ZIP file downloaded and saved to:": "ZIP 已下载并保存到：",
    "No matching release found.": "未找到匹配版本。",
    "Failed - No matching release found.": "失败 - 未找到匹配版本。",
    "Version directory already exists. Skipping download.": "版本目录已存在，跳过下载。",

    # 状态栏 · 蜂窝
    "Primary Cellular": "主蜂窝网络",
    "Secondary Cellular": "副蜂窝网络",
    "Default": "默认",
    "Force Show": "显示",
    "Force Hide": "隐藏",
    "Change Carrier Text": "修改运营商名",
    "Carrier Text": "运营商名",
    "Change Service Badge Text": "修改服务角标文字",
    "Service Badge Text": "服务角标文字",
    "Change Data Network Type": "修改数据网络类型",
    "Change Signal Strength": "修改信号强度",
    "0 Bars": "0 格",
    " Bar": " 格",
    " Bars": " 格",
    "Change Status Bar Time Text*": "修改状态栏时间文字*",
    "Status Bar Time Text": "状态栏时间",
    "Change Breadcrumb Text": "修改上级标签",
    "Breadcrumb Text": "上级标签",
    "Change Battery Detail Text": "修改电池详情文字",
    "Battery Detail Text": "电池详情文字",
    "Change Battery Icon Capacity": "修改电池图标电量",
    "Change Wi-Fi Signal Strength": "修改 Wi-Fi 信号强度",
    "Show Numeric Wi-Fi Strength": "数字显示 Wi-Fi 强度",
    "Show Numeric Cellular Strength": "数字显示蜂窝强度",
    "*When set to blank on notched devices, this will display the carrier name.":
        "*刘海机型留空时，这里会显示运营商名。",

    # 隐藏项
    "Hide Do Not Disturb": "隐藏勿扰模式",
    "Hide Airplane Mode": "隐藏飞行模式",
    "Hide Wi-Fi^": "隐藏WiFi^",
    "Hide Battery": "隐藏电池",
    "Hide Bluetooth": "隐藏蓝牙",
    "Hide Alarm": "关闹钟",
    "Hide Location": "隐藏定位",
    "Hide Rotation Lock": "隐藏旋转锁定",
    "Hide AirPlay": "隐藏投射",
    "Hide CarPlay": "隐藏车载",
    "Hide VPN": "VPN",
    "^Will also hide cellular data indicator.": "^也会隐藏蜂窝数据图标。",
    'Hide "Video Effects" and "Mic Mode" Modules': "隐藏视频效果与麦克风模块",

    # 主屏幕选项
    "UI Animation Speed": "UI 动画速度",
    "1 (Default)": "1(默认)",
    " (Fast)": "(快)",
    " (Default)": "(默认)",
    " (Slow)": "(慢)",
    "Lock Screen Footnote Text": "锁屏底部注脚文字",
    "Footnote Text": "注脚文字",
    "Disable Lock After Respring": "重启后不自动锁屏",
    "Disable Screen Dimming While Charging": "充电时不自动变暗",
    "Disable Low Battery Alerts": "关闭低电量提醒",
    "Disable Breadcrumbs": "关闭上级标签",
    "Play Sound on Shutdown": "关机时播放声音",
    "Permanently Allow Receiving AirDrop from Everyone": "永久允许接收所有人隔空投送",

    # 内部选项
    "Show Build Version in Status Bar": "状态栏显示构建号",
    "Force Right-to-Left Layout": "强制从右到左排版",
    "Enable Metal HUD Debug": "启用Metal HUD调试",
    "Enable Accessory Developer": "启用配件开发者",
    "Enable iMessage Debugging": "启用 iMessage 调试",
    "Enable Continuity Debugging": "启用连续互通调试",
    "Enable FaceTime Debugging": "启用 FaceTime 调试",
    "Enable App Store Debug Gesture": "启用 App Store 调试手势",
    "Enable Notes Debug Mode": "启用备忘录调试",
    "Show Touches With Debug Info": "显示触点与调试信息",
    "Hide Respring Icon": "隐藏注销图标",
    "Vibrate on Raise-to-Wake": "抬起唤醒时震动",
    "Play Sound on Paste": "粘贴播放声音",
    "Show Notifications for System Pastes": "系统粘贴时弹出通知",

    # 设置选项
    "Skip Setup (Recommended)": "跳过设置(推荐)",
    "Disable OTA Updates": "禁用 OTA 更新",
    "Enable Supervision": "开启监管模式",
    "Organization Name": "组织名称",

    # 应用页
    "Modified Tweaks:": "修改项：",
    "  Apply Changes": "  应用更改",
    "Ready!": "就绪",
    "Remove All Tweaks": "全部还原",
    "Deep Clean": "大清理",
    "Status: Complete": "状态：完成",
    "Standard Output:": "标准输出：",
    "Error Output:": "错误输出:",
    "Border": "边框",
    "Add to Device": "加入设备",
    "Hidden Name (": "隐藏名称(",
    " Icons": "图标",

    # 进度 / 结果
    "Copying restore files...": "复制恢复文件…",
    "Generating backup...": "生成备份中…",
    "Restoring backup to device...": "恢复备份到设备…",
    "Generating theme folder...": "生成主题文件夹…",
    "Copying enabled tweaks...": "复制已启用修改…",
    "Restore Successful.": "恢复成功。",
    "All done! Your device will now restart.\n\nYou should see a black loading screen after entering your passcode - it will disappear after a few seconds.\n\nImportant: If you are presented with a setup, select \"Customize\" > \"Don't transfer apps and data\" and your phone should return to the homescreen as normal.":
        "全部完成！设备即将重启。\n\n输入密码后会出现黑屏加载界面，几秒后自动消失。\n\n"
        "重要：若弹出设置向导，请选「自定义」→「不传输应用与数据」，手机会正常回到主屏幕。",
    "Success!": "成功",
    "Error!": "错误",
    "Failed.": "失败",

    # 确认对话框
    "This will remove all tweaks previously added with Cowabunga Lite (except themed app icons, you'll need to remove them manually).\n\nAre you sure?":
        "将移除所有用 Cowabunga Lite 添加的修改（替换过的应用图标除外，需你手动删除）。\n\n确定继续？",
    "This will remove all tweaks previously added with Cowabunga Lite (except themed app icons, you'll need to remove them manually).\n\nIt will also remove any tweaks that may have been set with older versions.\n\nAre you sure?":
        "将移除所有用 Cowabunga Lite 添加的修改（替换过的应用图标除外，需你手动删除）。\n\n"
        "同时会移除旧版本可能设置过的修改。\n\n确定继续？",

    # 位置模拟的报错输出
    "ERROR: Device %s not found!\n": "错误：没有设备%s\n",
    "ERROR: No device found!\n": "错误：无设备\n",
    "ERROR: Could not start the simulatelocation service: %s\nMake sure a developer disk image is mounted!\n":
        "错误：无法启动位置模拟服务：%s\n请确认已挂载开发者磁盘映像！\n",
    "ERROR: Could not connect to simulatelocation service (%d)\n":
        "错误：无法连接位置模拟服务(%d)\n",

    # 报错信息
    "Failed to create the directory: ": "创建目录失败：",
    "Failed to create directory: ": "创建目录失败：",
    "Failed - Failed to create directory: ": "失败 - 创建目录失败：",
    "Failed to create directory.": "创建目录失败。",
    "Error creating workspace directory": "创建工作区目录失败",
    "Output folder already exists. Deleting...": "输出文件夹已存在，删除中…",
    "Input folder does not exist.": "输入文件夹不存在。",
    "Failed to remove directory:": "删除目录失败：",
    "Failed to open file:": "打开文件失败:",
    "Failed to open source file:": "打开源文件失败：",
    "Failed to create destination file:": "创建目标文件失败：",
    "Failed to open output file": "打开输出文件失败",
    "Failed to create output file": "创建输出文件失败",
    "Failed to create Info.plist file": "创建 Info.plist 失败",
    "Failed to create Status.plist file": "创建 Status.plist 失败",
    "Failed to save ZIP file:": "保存 ZIP 失败：",
    "Failed - Failed to save ZIP file: ": "失败 - 保存 ZIP 失败：",
    "Error copying theme icon!": "复制图标失败！",
    "Error: Unable to write the icon data to file.": "错误：无法把图标数据写入文件。",
    "Failed to load preview image from data": "无法从数据生成预览图",
    "Couldn't copy folder ": "无法复制：",
    "Failed - ": "失败 - ",
}

# ── 需要「搬家」的短词：中文比原文长，写入空白区再改指针 ──
R = {
    "Apply": "应用",
    "Theme": "主题",
    "Phone": "手机",
    "Sure?": "确定？",
    "Done!": "完成！",
}


# ── 工具 ──────────────────────────────────────────────────────────────
def nul_bounded(buf, needle):
    """找出 needle 作为「独立 C 字符串」出现的所有文件偏移。"""
    out, st = [], 0
    while True:
        i = buf.find(needle, st)
        if i < 0:
            return out
        before = buf[i - 1] if i > 0 else 0
        after = buf[i + len(needle)] if i + len(needle) < len(buf) else 0
        if before == 0 and after == 0:
            out.append(i)
        st = i + 1


def pe_layout(data):
    e = struct.unpack_from("<I", data, 0x3C)[0]
    coff = e + 4
    nsec = struct.unpack_from("<H", data, coff + 2)[0]
    opt_size = struct.unpack_from("<H", data, coff + 16)[0]
    opt = coff + 20
    magic = struct.unpack_from("<H", data, opt)[0]
    base = (struct.unpack_from("<Q", data, opt + 24)[0] if magic == 0x20B
            else struct.unpack_from("<I", data, opt + 28)[0])
    sec, secs = opt + opt_size, []
    for i in range(nsec):
        o = sec + i * 40
        name = data[o:o + 8].rstrip(b"\0").decode("latin1")
        vs, va, rs, ra = struct.unpack_from("<IIII", data, o + 8)
        secs.append((name, va, vs, ra, rs))
    return base, secs


def fo_to_va(secs, base, fo):
    for _n, va, _vs, ra, rs in secs:
        if ra and ra <= fo < ra + rs:
            return base + va + (fo - ra)
    return None


def lea_refs(data, secs, base, va):
    """在 .text 中找 lea reg,[rip+disp32] 指向 va 的位置，返回 [(指令在文件中的偏移, 指令VA)]"""
    text = [s for s in secs if s[0] == ".text"][0]
    _n, tva, tvs, tra, _rs = text
    body = data[tra:tra + tvs]
    out = []
    for m in range(len(body) - 7):
        if body[m] in (0x48, 0x4C) and body[m + 1] == 0x8D and (body[m + 2] & 0xC7) == 0x05:
            disp = struct.unpack_from("<i", body, m + 3)[0]
            insn_va = base + tva + m
            if insn_va + 7 + disp == va:
                out.append((tra + m, insn_va))
    return out


# ── 主体 ──────────────────────────────────────────────────────────────
def build(orig):
    buf = bytearray(orig)
    base, secs = pe_layout(orig)

    done, missing, overflow, holes = [], [], [], []
    for en, zh in T.items():
        eb, zb = en.encode("utf-8"), zh.encode("utf-8")
        hits = nul_bounded(orig, eb)
        if not hits:
            missing.append(en)
            continue
        if len(zb) > len(eb):
            overflow.append((en, len(eb), zh, len(zb)))
            continue
        for i in hits:
            buf[i:i + len(zb)] = zb
            for k in range(i + len(zb), i + len(eb)):
                buf[k] = 0
            holes.append((i + len(zb), i + len(eb)))
        done.append(en)

    # 缩水最多的那块空白区拿来放新词
    holes.sort(key=lambda h: h[1] - h[0], reverse=True)
    moved = []
    if holes:
        hp, hend = holes[0]
        for en, zh in R.items():
            zb = zh.encode("utf-8")
            ok = True
            slots = nul_bounded(orig, en.encode("utf-8"))
            if not slots:
                missing.append(en)
                continue
            for slot in slots:
                va = fo_to_va(secs, base, slot)
                refs = lea_refs(bytes(buf), secs, base, va)
                if not refs:
                    ok = False
                    continue
                if hp + len(zb) + 1 > hend:
                    ok = False
                    break
                new_va = fo_to_va(secs, base, hp)
                buf[hp:hp + len(zb)] = zb
                buf[hp + len(zb)] = 0
                for fo, insn_va in refs:
                    struct.pack_into("<i", buf, fo + 3, new_va - (insn_va + 7))
                hp += len(zb) + 1
                moved.append((en, zh))
            if not ok:
                missing.append(en)
    return bytes(buf), done, missing, overflow, moved


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    exe = os.path.join(here, EXE)
    bak = exe + ".bak"
    args = sys.argv[1:]

    if not os.path.exists(exe):
        print(f"找不到 {EXE}。请把本脚本放进 Cowabunga Lite 的文件夹再运行。")
        return 1

    if "--restore" in args:
        if not os.path.exists(bak):
            print("没有备份文件，无法还原。")
            return 1
        import shutil
        shutil.copy2(bak, exe)
        print("已还原为英文原版。")
        return 0

    if os.path.exists(bak):
        base_file = bak
    else:
        base_file = exe
        if "--check" not in args:
            import shutil
            shutil.copy2(exe, bak)
            print("已备份原版 →", os.path.basename(bak))

    with open(base_file, "rb") as f:
        orig = f.read()

    new, done, missing, overflow, moved = build(orig)

    print(f"就地替换 {len(done)} 条，搬家改指针 {len(moved)} 条")
    if moved:
        print("  搬家：", "、".join(f"{a}→{b}" for a, b in moved))
    if missing:
        print(f"未匹配 {len(missing)} 条：", "、".join(missing[:8]))
    if overflow:
        print(f"译文超长跳过 {len(overflow)} 条：")
        for en, el, zh, zl in overflow:
            print(f"   - {en!r} 原文 {el} 字节 / 译文 {zl} 字节")

    if "--check" in args:
        print("（--check：未写入）")
        return 0

    with open(exe, "wb") as f:
        f.write(new)
    print("完成，已写入", EXE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
