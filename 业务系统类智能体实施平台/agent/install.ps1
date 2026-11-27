# 知识工程实施Agent 安装/更新脚本
# 用法：pwsh -File agent\install.ps1
# 作用：1) 遍历 agent\skill 下所有技能子目录，逐个同步到用户技能目录（先删后拷）  2) 提示bundle安装步骤
# 说明：技能目录被DSH热.watch，body改动重开会话即生效；新增/删除技能文件也无需重启DSH。新增技能只需在 skill\ 下建子目录（含SKILL.md），重跑本脚本即可。

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)

$skillRoot = Join-Path $PSScriptRoot 'skill'
$dshHome = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $env:USERPROFILE '.dsh' }
$skillsDir = Join-Path $dshHome 'skills'

$skills = @(Get-ChildItem -LiteralPath $skillRoot -Directory | Sort-Object Name)
if ($skills.Count -eq 0) {
    throw "技能源目录为空：$skillRoot"
}

$installed = @()
foreach ($skill in $skills) {
    $src = $skill.FullName
    if (-not (Test-Path (Join-Path $src 'SKILL.md'))) {
        throw "技能源缺少SKILL.md：$src"
    }
    $dst = Join-Path $skillsDir $skill.Name
    New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
    if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
    Copy-Item -Recurse -Force $src $dst
    $installed += $skill.Name
    Write-Host "[OK] 技能已安装到 $dst"
}

Write-Host ''
Write-Host "共同步 $($installed.Count) 个技能：$($installed -join '、')"
Write-Host ''
Write-Host '下一步（bundle 预设，只需首次或变更后执行）：'
Write-Host '  在DSH会话中让Agent执行：plugin_manager install_bundle，target 为以下目录：'
Write-Host "  $PSScriptRoot\bundle"
Write-Host ''
Write-Host '安装后在DSH新建会话时选择预设「知识工程实施」即可使用。'
Write-Host '技能文件的后续修改：重跑本脚本同步（或直接编辑用户技能目录下对应文件夹）。'
