<#
.SYNOPSIS
PowerShell runner for standalone skill repository fin-ar-aging-credit-control.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/fin-ar-aging-credit-control'
)

$ErrorActionPreference = 'Stop'
$SkillId = '231'
$SkillSlug = 'fin-ar-aging-credit-control'
$RepoUrl = 'https://github.com/vbc-official/fin-ar-aging-credit-control.git'

$RequiredInputs = @(
    @{ Field = 'Sổ chi tiết công nợ TK 131'; Detail = 'Danh sách toàn bộ hóa đơn chưa thanh toán theo từng khách hàng, ngày xuất hóa đơn, ngày đáo hạn, số tiền còn lại.' },
    @{ Field = 'Doanh thu bán chịu (Credit Sales)'; Detail = 'Tổng doanh thu phát sinh theo hình thức công nợ trong kỳ (tháng/quý/năm) để tính DSO.' },
    @{ Field = 'Hồ sơ pháp lý & Tài chính khách hàng'; Detail = 'Giấy phép ĐKKD, lịch sử thanh toán 6-12 tháng gần nhất, quy mô và uy tín thanh toán của khách hàng.' },
    @{ Field = 'Chính sách bán hàng hiện hành'; Detail = 'Thời hạn nợ chuẩn (Net 15, Net 30, Net 45), điều kiện chiết khấu thanh toán sớm (nếu có).' }
)
$Checklist = @(
    'Bảng Báo cáo tuổi nợ phải thu (AR Aging Dashboard) kèm chỉ số DSO và CEI theo tháng.',
    'Ma trận phân hạng tín dụng và hạn mức công nợ (Credit Policy Matrix) theo nhóm khách hàng.',
    'Quy trình nhắc nợ chuẩn 4 cấp độ (Dunning Process) và bộ mẫu email/công văn nhắc nợ.',
    'Bảng theo dõi trích lập dự phòng phải thu khó đòi và lịch gửi biên bản đối chiếu công nợ.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Quản trị tuổi nợ phải thu (AR Aging) và hạn mức tín dụng khách hàng'
            Category = 'Tài chính Doanh nghiệp, Dòng tiền & Gọi vốn'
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
