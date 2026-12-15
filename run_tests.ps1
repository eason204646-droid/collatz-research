<#
.SYNOPSIS
    一键运行冰雹猜想项目的全部常规测试、证书与交叉核验。

.DESCRIPTION
    按 README.md「复核方法与记录」列出的命令依次执行。任一项失败时
    继续运行其余项，最后给出汇总并以非零退出码结束。

.PARAMETER Python
    Python 解释器，默认 "python"。可用 -Python py 等方式覆盖。
#>
param(
    [string]$Python = "python"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $root

$pyVer = (& $Python --version 2>&1 | Out-String).Trim()
Write-Host "============================================================"
Write-Host " 冰雹猜想：全量测试与证书核验"
Write-Host " Python : $Python ($pyVer)"
Write-Host " 工作目录: $root"
Write-Host "============================================================"

$steps = @(
    @{ Name = '单元测试 (unittest discover)'; Args = @('-O', '-m', 'unittest', 'discover', '-v') }
    @{ Name = '下降与整数证书重放 (replay)'; Args = @('-m', 'collatz.replay') }
    @{ Name = '已存四阶矩结果 (primitive)'; Args = @('-m', 'collatz.primitive') }
    @{ Name = '窄循环证书 (narrow)'; Args = @('-O', '-m', 'collatz.narrow') }
    @{ Name = '偏差窗口证书 (defects)'; Args = @('-O', '-m', 'collatz.defects') }
    @{ Name = '交叉核验：普通数组 (audit_grid)'; Args = @('-O', '-m', 'tests.audit_grid') }
    @{ Name = '交叉核验：取整求和 (audit_lattice)'; Args = @('-O', '-m', 'tests.audit_lattice') }
    @{ Name = '交叉核验：四重差 (audit_differences)'; Args = @('-O', '-m', 'tests.audit_differences') }
    @{ Name = '碰撞表重算 (collision)'; Args = @('-O', '-m', 'collatz.collision', '--max-bits', '20') }
    @{ Name = '单步表重算 (increments)'; Args = @('-O', '-m', 'collatz.increments', '--max-bits', '20') }
)

$results = @()
foreach ($step in $steps) {
    Write-Host ""
    Write-Host ("---- {0} ----" -f $step.Name)
    $pyArgs = $step.Args
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    & $Python @pyArgs
    $code = $LASTEXITCODE
    $sw.Stop()
    $status = if ($code -eq 0) { '通过' } else { "失败(退出码 $code)" }
    $results += [pscustomobject]@{
        项目 = $step.Name
        结果 = $status
        秒数 = [math]::Round($sw.Elapsed.TotalSeconds, 1)
        退出码 = $code
    }
}

Write-Host ""
Write-Host "================ 汇总 ================"
($results | Format-Table -AutoSize | Out-String).TrimEnd() | Write-Host
$failed = @($results | Where-Object { $_.退出码 -ne 0 })
if ($failed.Count -gt 0) {
    Write-Host ("有 {0} 项失败。" -f $failed.Count)
    exit 1
}
Write-Host ("全部 {0} 项通过。" -f $results.Count)
exit 0
