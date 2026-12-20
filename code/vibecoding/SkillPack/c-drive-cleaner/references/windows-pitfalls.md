# Windows 清理陷阱库

每条都来自实战。格式：现象 → 根因 → 正确做法 → 检测方法。

---

## 1. 删除动作被重定向进回收站，空间不释放

**现象**
删了 25 GB，`C:\Users` 确实瘦了 10 GB，但 C 盘可用空间反而**变少**了 12 GB。用户目录空了，空间没回来。

**根因**
某些环境（含部分 Agent 运行时、安全软件、被 hook 的 `Remove-Item`）会把删除动作转成"移入回收站"。文件从原位置消失了，但物理数据仍在 `C:\$Recycle.Bin`，而回收站和源文件在同一个卷上——**净释放为零**。

`robocopy /MOVE` 也踩过这个坑：文件复制到目标盘成功，源端删除却被重定向进回收站。

**正确做法**
- 首选永久删除通道：`cmd /c rd /s /q "路径"`（命令提示符的 rd 不经过回收站）
- 或 .NET 接口：`[System.IO.Directory]::Delete($path, $true)` / `[System.IO.File]::Delete($path)`
- 已经产生回收站内容的，**清空回收站才算完成**
- 清空后再复查可用空间；没涨就是没清干净

**检测**
删除前后各读一次 `(Get-PSDrive C).Free`，同时枚举 `C:\$Recycle.Bin` 大小。三者联动看：源目录降了 + 回收站涨了 + 可用空间没变 → 就是这个坑。

---

## 2. 宿主程序的文件快照导致空间反向膨胀

**现象**
清理过程中 C 盘可用空间持续下降，最后比开始时还少。找到元凶：`<user>\.workbuddy\workspace\sessions\<id>\modify_backup_v2` 有 14 GB，且文件时间戳是我每次执行命令的时刻。删掉后几秒内又有新文件出现（`state.json`、`commits\3`、`commits\4`），越删越多。

**根因**
带"文件修改快照/撤销"能力的宿主程序（AI IDE、WorkBuddy 等）会在文件被修改或删除**之前**保留一份副本，用于回滚。清理大量缓存时，它把这批缓存又备份了一份到系统盘——等于搬走的文件以快照形式留在原地。

更糟的是**删快照本身就是一次文件修改**，会触发新的快照，形成死循环。

**正确做法**
- **不要试图在程序运行时删除它自己的快照目录**，一定会重建
- 完全退出宿主程序（含托盘常驻、后台进程），确认进程数为 0，再删
- 无法退出时：接受这部分残留，在报告中如实说明"还有 X GB 需关闭程序后清理"，并给出可复制的命令让用户自己收尾
- 用户主动要求手动清理时，写一份操作手册（含进程检查、删除、验证、排错），比口头描述可靠

**检测**
清理过程中若可用空间下降，立刻按目录逐层定位最近修改的大文件：
```powershell
Get-ChildItem $env:USERPROFILE -Recurse -Force -File -ErrorAction SilentlyContinue |
  Where-Object { $_.Length -gt 0.3GB -and $_.LastWriteTime -gt (Get-Date).AddHours(-1) } |
  Sort-Object Length -Descending | Select-Object -First 10
```

---

## 3. 回收站真实大小读不准

**现象**
首次扫描报 `C:\$Recycle.Bin` 只有 0.28 GB，几十分钟后同一路径读到 23.27 GB。差点据此给出错误的清理计划。

**根因**
`Get-ChildItem C:\$Recycle.Bin` 需要进入各 SID 子目录，权限不足时静默跳过，只统计到能读的部分（通常是当前用户最近的少量条目）。`-ErrorAction SilentlyContinue` 让失败完全无声。

**正确做法**
- 按 SID 分别枚举并输出每个 SID 的大小和文件数，异常会立刻暴露
- 用 `Clear-RecycleBin` 前先枚举内容按扩展名聚合，确认里面是什么
- 与"已用空间 - 各目录求和"交叉验证

**检测**
```powershell
$rb = "C:\" + '$Recycle.Bin'
Get-ChildItem -LiteralPath $rb -Force -Directory | ForEach-Object {
  $s = (Get-ChildItem -LiteralPath $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue |
        Measure-Object -Property Length -Sum).Sum
  "{0}  {1:N2} GB" -f $_.Name, ($s/1GB)
}
```

**补充陷阱：盘符拼接出双冒号**

`$drive` 如果本身已经是 `"C:"`，再拼接 `':\路径'` 会得到 `C::\路径`（两个冒号）。此时 `Test-Path` 和 `[System.IO.Directory]::Exists` 一律返回 `False`，表现和"目录不存在 / 权限不足"完全一样，极易误判成权限问题。

正确写法：
- `$drive + '\$Recycle.Bin'`（省掉前导冒号）
- 或 `Join-Path ($drive + "\") '$Recycle.Bin'`

排查手段：把拼出来的路径原样打印一次，肉眼找 `::`、`\\`、重复斜杠。**在怀疑权限之前先怀疑字符串拼接**。

---

## 4. WinSxS 硬链接虚高，且绝不能手删

**现象**
`C:\Windows\WinSxS` 显示 18.40 GB，被当成最大清理目标。

**根因**
WinSxS 用硬链接指向 `System32` 等处的同一份数据，`Get-ChildItem` 逐文件求和会把同一份数据算多次。真实独占占用远小于显示值，通常"可清理量"只有 1-3 GB。

**正确做法**
- **绝不手动删除或移动 WinSxS 内任何文件**——会导致 Windows 更新失败、组件无法修复、无法回滚、可能开不了机
- 唯一合法途径：`DISM /Online /Cleanup-Image /StartComponentCleanup /ResetBase`
- 先用 `/AnalyzeComponentStore` 看真实可回收量，再决定值不值得做

**检测**
`dism /Online /Cleanup-Image /AnalyzeComponentStore`。注意这条需要管理员，普通权限报 **错误 740**。

---

## 5. 需要管理员权限的系统命令

**现象**
`dism` 报 `错误: 740  需要提升权限才能运行 DISM`。`vssadmin list shadowstorage` 报权限不足。

**正确做法**
- 明确告知用户这些操作需要管理员，不要假装能绕过去
- 无法提权时：在报告里给出用户可自行执行的完整命令
- `Get-CimInstance Win32_ShadowCopy` 通常无需提权就能判断有无卷影副本，先用它替代 `vssadmin`

---

## 6. 窗口关闭 ≠ 进程退出

**现象**
优雅关闭 Edge 主窗口后仍有 8 个进程；再等 24 秒仍有 7 个。网易云窗口关了还留 3 个。缓存文件始终被锁，robocopy 跳过文件。

**根因**
"关闭浏览器后继续运行后台应用"（Edge/Chrome 均有此设置）、托盘常驻、扩展后台进程。

**正确做法**
1. 先 `CloseMainWindow()` 优雅关闭，保住用户的标签页和会话
2. 等待若干秒后仍残留的，再 `taskkill /F /IM`——此时已无可见窗口，强杀不会丢未保存数据
3. 关完必须验证进程数归零，再动缓存目录

**检测**
```powershell
Get-Process msedge, chrome, cloudmusic -ErrorAction SilentlyContinue |
  Select-Object ProcessName, Id
```

---

## 7. 出错时不要反复重试，先止血

**现象**
`robocopy /MIR` 清空快照失败后重试，导致回收站从 14 GB 涨到 28 GB，可用空间从 79 GB 掉到 54 GB。

**根因**
每次失败的重试本身都可能产生新的副作用（新的回收站条目、新的快照）。在未知机制下重试，等于叠加未知副作用。

**正确做法**
- 失败 → 停下来测当前状态 → 找到根因 → 换机制
- 已经在恶化的（空间持续下降），**先做减法止血**：清空回收站、结束占用进程，把状态拉回可控
- 明确记录已经发生的副作用，不要向用户隐瞒恶化过程

---

## 8. Windows\Installer 不是垃圾

**现象**
`C:\Windows\Installer` 常有 1-3 GB，容易被当成缓存清理。

**根因**
里面是 MSI/MSP 安装缓存，卸载、修复、升级、以及"更改功能"都要用它。

**正确做法**
不碰。真要处理只能用官方工具 `PatchCleaner` 这类专门识别孤儿文件的工具，且必须先备份。

---

## 9. "关休眠""关分页文件"不一定有收益

**现象**
准备按教程关休眠省 8 GB，结果发现这台机器休眠本来就没启用，分页文件也早就设在 D 盘。

**正确做法**
动手前先查，别照搬教程：

```powershell
powercfg /a                                    # 休眠是否可用
Get-CimInstance Win32_PageFileUsage            # 分页文件在哪、多大
```

`hiberfil.sys` / `pagefile.sys` 在 C 盘根目录时才有收益。分页文件移到其他盘属于系统配置变更，需单独征得同意，不是"清理"。

---

## 10. 缓存目录 ≠ 用户数据

**现象**
网易云音乐目录 8.02 GB，其中 `Cache` 7.29 GB、`Library` 0.43 GB。若整个删掉，用户下载的歌曲会一起没。

**正确做法**
对每个应用目录先分一层，只清缓存子目录：
- 网易云：`Cache` 可清，`Library`（下载的歌）不可动
- 浏览器：`Cache`、`Code Cache`、`Service Worker\CacheStorage` 可清；`Bookmarks`、`History`、`Login Data`、`Local Storage` 不可动
- IDE：`caches`、`index`、`log` 可清；`config`、`plugins` 不可动

**判据**：删了程序会不会重新生成同样的内容。会 → 缓存；不会 → 数据。

---

## 11. 第三方"一键清理"不要用

它们会清注册表、删"疑似垃圾"的日志和备份、装捆绑软件。收益（通常 < 2 GB）远小于风险。系统自带的磁盘清理（`cleanmgr`）和存储感知已经覆盖绝大部分场景。

---

## 12. 长路径导致删除失败

**现象**
`Remove-Item` 或 `rd` 报"路径过长""目录不是空的"，但目录明明存在。

**根因**
Windows 默认 MAX_PATH 260 字符。深层缓存目录（如 `Snapshots\<hash>\<hash>\...`）很容易超限。

**正确做法**
- `\\?\` 前缀绕过限制：`[System.IO.Directory]::Delete("\\?\$path", $true)`
- `robocopy` 原生支持长路径，移动场景优先用它

---

## 13. 隔离备份前先算目标盘空间

**现象**
打算把 25 GB 移到 D 盘，而 D 盘只剩 20 GB。

**正确做法**
先读所有盘的可用空间，选余量足够的；不够就先只隔离其中一部分，或者直接进入"让用户确认删除"的流程。**不要把磁盘写满**——系统盘之外的盘写满同样会引发问题。

---

## 14. 目录求和永远对不上"已用空间"

**现象**
`Windows + Users + Program Files + ProgramData` 求和 121 GB，`已用` 130 GB，差 9 GB。

**根因**
差额来自：回收站、NTFS 元数据（MFT、日志）、系统还原点/卷影副本、权限不可读的目录、硬链接重复计算。

**正确做法**
差额 5 GB 以内属正常，超过就要查。查的顺序：回收站 → 卷影副本 → 权限拒绝目录 → 快照类目录。**不要因为"差不多"就跳过**，本次最大的两个空间黑洞（回收站 23 GB、快照 14 GB）都是靠对账差额发现的。
