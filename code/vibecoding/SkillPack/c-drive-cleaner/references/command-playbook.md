# 命令手册

全部在 Windows PowerShell 5.1 实测通过。注意兼容性：不要用三元运算符、`??`、`&&`、`||`。

---

## 0. 通用尺寸统计函数

后续命令都依赖它。放在每个脚本开头：

```powershell
function Get-Sz($p) {
  if (-not (Test-Path -LiteralPath $p)) { return $null }
  $s = (Get-ChildItem -LiteralPath $p -Recurse -Force -File -ErrorAction SilentlyContinue |
        Measure-Object -Property Length -Sum).Sum
  if ($null -eq $s) { $s = 0 }
  return $s
}
```

`-Force` 必须加，否则跳过隐藏/系统文件，尺寸会严重偏小。
`-ErrorAction SilentlyContinue` 会静默吞掉权限错误——这正是"回收站少算 90%"的成因，关键目录要单独按子项枚举。

---

## 1. 容量基线

```powershell
$c = Get-PSDrive C
"总容量: {0:N2} GB" -f (($c.Used + $c.Free)/1GB)
"已使用: {0:N2} GB" -f ($c.Used/1GB)
"可用:   {0:N2} GB" -f ($c.Free/1GB)
"使用率: {0:N1} %"   -f ($c.Used/($c.Used + $c.Free)*100)
```

所有盘一次列全，用于选隔离盘：

```powershell
Get-PSDrive -PSProvider FileSystem |
  Where-Object { $_.Used -ne $null } |
  ForEach-Object { "{0}: 可用 {1:N2} GB" -f $_.Name, ($_.Free/1GB) }
```

---

## 2. 顶层目录分布

```powershell
foreach ($t in @("C:\Windows","C:\Users","C:\Program Files","C:\Program Files (x86)","C:\ProgramData","C:\Recovery")) {
  $s = Get-Sz $t
  if ($null -eq $s) { "{0,-32} [不存在]" -f $t } else { "{0,-32} {1,9:N2} GB" -f $t, ($s/1GB) }
}
```

`C:\Windows` 单项耗时 1 分钟左右，属正常。目录多时用后台任务并行，避免单命令超时。

---

## 3. 回收站真实大小（按 SID）

```powershell
$rb = "C:\" + '$Recycle.Bin'
Get-ChildItem -LiteralPath $rb -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $items = Get-ChildItem -LiteralPath $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue
  "{0}  {1,8:N2} GB  {2} 个文件" -f $_.Name, (($items | Measure-Object Length -Sum).Sum/1GB), $items.Count
}
```

按扩展名看内容构成（清空前必须做）：

```powershell
Get-ChildItem -LiteralPath $rb -Force -Recurse -File -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -like '$R*' } |
  Group-Object Extension |
  Sort-Object { ($_.Group | Measure-Object Length -Sum).Sum } -Descending |
  Select-Object -First 10 |
  ForEach-Object { "{0,-10} {1,6} 个  {2,7:N2} GB" -f $_.Name, $_.Count, ((($_.Group | Measure-Object Length -Sum).Sum)/1GB) }
```

注意：`$Recycle.Bin` 里有 `$R`（数据）和 `$I`（元数据）成对文件，只统计 `$R*` 才是真实体积。

PowerShell 里写 `$Recycle.Bin` 会被当成变量展开，必须用 `'$Recycle.Bin'` 单引号或反引号转义。

---

## 4. 缓存目标逐项体检

```powershell
$L = $env:LOCALAPPDATA
$rel = @(
  "Microsoft\Edge\User Data\Default\Service Worker\CacheStorage",
  "Microsoft\Edge\User Data\Default\Cache",
  "Microsoft\Edge\User Data\Default\Code Cache",
  "Google\Chrome\User Data\Default\Cache",
  "Google\Chrome\User Data\Default\Code Cache",
  "Google\Chrome\User Data\Default\Service Worker",
  "NetEase\CloudMusic\Cache",
  "Temp"
)
foreach ($r in $rel) {
  $p = Join-Path $L $r
  $s = Get-Sz $p
  if ($null -eq $s) { "{0,-62} [无]" -f $r } else { "{0,-62} {1,8:N2} GB" -f $r, ($s/1GB) }
}
```

逐层下钻（找大目录里的具体大户）：

```powershell
Get-ChildItem (Join-Path $L "Microsoft") -Force -Directory -ErrorAction SilentlyContinue |
  ForEach-Object { $s = Get-Sz $_.FullName; if ($s -gt 0.3GB) { [PSCustomObject]@{N=$_.Name; G=[math]::Round($s/1GB,2)} } } |
  Sort-Object G -Descending |
  ForEach-Object { "{0,-40} {1,8:N2} GB" -f $_.N, $_.G }
```

---

## 5. 环境事实核查

```powershell
"=== 休眠 ==="; powercfg /a
"=== 分页文件 ==="; Get-CimInstance Win32_PageFileUsage
"=== 卷影副本 ==="
$sc = Get-CimInstance Win32_ShadowCopy -ErrorAction SilentlyContinue
if ($sc) { "数量: " + @($sc).Count } else { "无" }
```

---

## 6. 进程占用检查与关闭

```powershell
"=== 缓存占用进程 ==="
Get-Process msedge, chrome, cloudmusic, QQMusic -ErrorAction SilentlyContinue |
  Select-Object ProcessName, Id, MainWindowTitle
```

优雅关闭（保标签页）：

```powershell
Get-Process msedge -ErrorAction SilentlyContinue |
  Where-Object { $_.MainWindowHandle -ne 0 } |
  ForEach-Object { $_.CloseMainWindow() | Out-Null }
Start-Sleep -Seconds 8
```

等待并确认（最多等 24 秒）：

```powershell
for ($i = 0; $i -lt 12; $i++) {
  if (-not (Get-Process msedge -ErrorAction SilentlyContinue)) { break }
  Start-Sleep -Seconds 2
}
if (Get-Process msedge -ErrorAction SilentlyContinue) { "仍有残留，需强杀" } else { "已完全退出" }
```

残留的后台进程强杀（此时已无可见窗口，安全）：

```powershell
taskkill /F /IM msedge.exe
```

---

## 7. 跨盘隔离移动（首选方案）

```powershell
$q = "E:\C_drive_quarantine_20261129"
$L = $env:LOCALAPPDATA
New-Item -ItemType Directory -Force -Path $q | Out-Null

$rel = @("NetEase\CloudMusic\Cache", "Temp")
foreach ($r in $rel) {
  $src = Join-Path $L $r
  $dst = Join-Path $q $r
  if (-not (Test-Path -LiteralPath $src)) { continue }
  $before = (Get-Sz $src)
  robocopy $src $dst /MOVE /E /R:1 /W:1 /MT:16 /NFL /NDL /NJH /NJS /NP /XJ | Out-Null
  $code = $LASTEXITCODE
  $after = 0
  if (Test-Path -LiteralPath $src) { $after = (Get-Sz $src) }
  "{0,-50} {1,7:N2} GB -> 残留 {2,5:N2} GB  rc={3}" -f $r, ($before/1GB), ($after/1GB), $code
}
```

参数说明：
- `/MOVE` 复制成功后删源
- `/MT:16` 多线程，小文件多时快 3-5 倍
- `/R:1 /W:1` 失败只重试 1 次，避免卡死
- `/XJ` 不跟随 junction，防止递归进别的盘
- `/NFL /NDL /NJH /NJS` 静音，只留返回码

返回码：`0-7` 成功（1=有复制，2=有额外文件被处理，3=1+2），`8+` 是错误，`9` 常见于文件被占用跳过。

**移动完必须验证隔离区体积**，确认数据真的落地了：

```powershell
"{0:N2} GB" -f ((Get-Sz $q)/1GB)
```

---

## 8. 永久删除（不进回收站）

优先 `rd`：

```powershell
cmd /c rd /s /q "C:\完整\路径"
```

长路径（>260 字符）或 `rd` 失败时用 .NET：

```powershell
[System.IO.Directory]::Delete("\\?\C:\完整\路径", $true)
```

逐文件删除并统计成败（可跳过被占用的部分）：

```powershell
$ok = 0; $bad = 0
foreach ($f in (Get-ChildItem -LiteralPath $target -Recurse -Force -File -ErrorAction SilentlyContinue)) {
  try {
    [System.IO.File]::SetAttributes($f.FullName, [System.IO.FileAttributes]::Normal)
    [System.IO.File]::Delete($f.FullName); $ok++
  } catch { $bad++ }
}
"成功 $ok / 失败 $bad"
```

先 `SetAttributes Normal`：缓存里常有只读/隐藏属性，不重置会 PermissionDenied。

---

## 9. 清空回收站

```powershell
Clear-RecycleBin -DriveLetter C -Force -ErrorAction SilentlyContinue
```

已知行为：
- 会打印进度条，1 万+ 文件要几十秒
- 有时抛"系统找不到指定的文件"但实际已完成，**必须复查体积确认**
- 一次没清完就再执行一次，不要以为失败

复查：

```powershell
$rb = "C:\" + '$Recycle.Bin'
"{0:N2} GB" -f ((Get-Sz $rb)/1GB)
```

---

## 10. DISM 组件清理（需管理员）

先分析再决定：

```powershell
dism /Online /Cleanup-Image /AnalyzeComponentStore
```

确认值得做再执行：

```powershell
dism /Online /Cleanup-Image /StartComponentCleanup /ResetBase
```

`/ResetBase` 会让已安装更新无法卸载，**必须单独征得用户同意**。
非管理员会报 `错误: 740`，不要尝试绕过。

---

## 11. 执行后验证

```powershell
$c = Get-PSDrive C
"可用: {0:N2} GB" -f ($c.Free/1GB)

$L = $env:LOCALAPPDATA
"AppData\Local: {0:N2} GB" -f ((Get-Sz $L)/1GB)
"回收站:        {0:N2} GB" -f ((Get-Sz ("C:\" + '$Recycle.Bin'))/1GB)
"隔离区:        {0:N2} GB" -f ((Get-Sz "E:\C_drive_quarantine_20261129")/1GB)
```

判定：可用空间增长量 ≈ 清理量 − 回收站残留 − 快照类新增。对不上就按陷阱库排查，别急着汇报成功。

---

## 12. 定位"刚长出来"的大文件

空间异常下降时的首选诊断：

```powershell
Get-ChildItem $env:USERPROFILE -Recurse -Force -File -ErrorAction SilentlyContinue |
  Where-Object { $_.Length -gt 0.3GB -and $_.LastWriteTime -gt (Get-Date).AddHours(-1) } |
  Sort-Object Length -Descending | Select-Object -First 15 |
  ForEach-Object { "{0,7:N2} GB  {1}  {2}" -f ($_.Length/1GB), $_.LastWriteTime.ToString('HH:mm'), $_.FullName }
```

---

## 13. 写文本交付物时的编码

中文文本存成 `.txt` 给用户用记事本打开，必须带 UTF-8 BOM，否则可能乱码：

```powershell
$txt = [System.IO.File]::ReadAllText($path, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllText($path, $txt, (New-Object System.Text.UTF8Encoding($true)))
```

验证前 3 字节应为 `239,187,191`。

---

## 14. 两个环境约束

- **不要在命令里写 `%VAR%` 形式的环境变量**，会被安全策略拦截；用 `$env:VAR`
- **避免在 `.ps1` 脚本里使用含中文的路径**，PS 5.1 按 ANSI 读脚本会乱码；中文路径直接写在命令行里执行更安全
