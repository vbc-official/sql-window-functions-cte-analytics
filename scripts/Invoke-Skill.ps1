<#
.SYNOPSIS
PowerShell runner for standalone skill repository sql-window-functions-cte-analytics.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/sql-window-functions-cte-analytics'
)

$ErrorActionPreference = 'Stop'
$SkillId = '056'
$SkillSlug = 'sql-window-functions-cte-analytics'
$RepoUrl = 'https://github.com/vbc-official/sql-window-functions-cte-analytics.git'

$RequiredInputs = @(
    @{ Field = 'Analytical Question'; Detail = 'Exact metric definitions, grouping dimensions, tie-breaking rules, and time granularity.' },
    @{ Field = 'Source Tables & Volume'; Detail = 'Fact/dimension table schemas and approximate row counts in the query window.' },
    @{ Field = 'SQL Dialect'; Detail = 'PostgreSQL, DuckDB, ClickHouse, BigQuery, or MySQL 8+.' },
    @{ Field = 'Performance Target'; Detail = 'Interactive dashboard (< 500 ms) vs scheduled batch report.' }
)
$Checklist = @(
    'Clean, formatted analytical SQL query with linear CTEs and explicit window frames.',
    'Tie-breaking and NULL/zero-division edge-case handling verified.',
    'Supporting composite index recommendation for PARTITION BY + ORDER BY keys.',
    'EXPLAIN (ANALYZE, BUFFERS) check confirming acceptable sort/memory usage.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Analytical SQL Using Window Functions, CTEs, and Rollups'
            Category = 'Database & SQL Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
