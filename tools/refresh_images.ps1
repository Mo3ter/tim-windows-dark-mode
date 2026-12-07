<#
重新加载 TIM 聊天图片。仅重启指定安装目录的 TIM，不修改资源、DLL 或聊天数据。
先保存未发送的输入，再使用 -Restart；不带该参数时只检查状态。
#>
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [Parameter(Mandatory = $true)]
    [string]$TimDir,
    [switch]$Restart
)
$ErrorActionPreference = 'Stop'

$exe = [IO.Path]::GetFullPath((Join-Path $TimDir 'Bin\TIM.exe'))
if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) {
    throw "未找到 TIM.exe: $exe"
}
$version = (Get-Item -LiteralPath $exe).VersionInfo.FileVersion
$targets = @(Get-CimInstance Win32_Process -Filter "Name='TIM.exe'" |
    Where-Object { $_.ExecutablePath -and
        [string]::Equals([IO.Path]::GetFullPath($_.ExecutablePath), $exe,
            [StringComparison]::OrdinalIgnoreCase) })
Write-Output "TIM $version，指定目录的进程数: $($targets.Count)"
if (-not $Restart) {
    Write-Output '如需重新加载聊天图片，保存未发送的输入后添加 -Restart。'
    return
}

if (-not $PSCmdlet.ShouldProcess($exe, '重启 TIM 以重新加载聊天图片')) {
    return
}
foreach ($target in $targets) {
    # PID 可能在查询后退出或被复用，停止前再次核对可执行文件。
    $current = Get-Process -Id $target.ProcessId -ErrorAction SilentlyContinue
    if (-not $current) { continue }
    if (-not [string]::Equals($current.Path, $exe, [StringComparison]::OrdinalIgnoreCase)) {
        throw "进程 $($target.ProcessId) 路径已变化，停止恢复。"
    }
    Stop-Process -InputObject $current -ErrorAction Stop
    if (-not $current.WaitForExit(15000)) {
        throw "TIM 进程 $($target.ProcessId) 未在 15 秒内退出，停止恢复。"
    }
}
$started = Start-Process -FilePath $exe -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden -PassThru
Write-Output "已启动 TIM，PID: $($started.Id)。请回到原聊天确认图片显示。"
