param(
    [Parameter(Mandatory = $true)]
    [string]$FilePath,

    [string]$AnalyzerUrl = 'https://ca-wcag-1965.graybay-4e80eca5.eastus2.azurecontainerapps.io/api/analyze',

    [ValidateSet('auto', 'true', 'false')]
    [string]$IncludeOCR = 'auto',

    [switch]$Raw
)

$ProgressPreference = 'SilentlyContinue'

if (-not (Test-Path $FilePath -PathType Leaf)) {
    throw "File not found: $FilePath"
}

$separator = if ($AnalyzerUrl.Contains('?')) { '&' } else { '?' }
$requestUrl = "$AnalyzerUrl${separator}includeOCR=$IncludeOCR"
$form = @{ file = Get-Item $FilePath }
$response = Invoke-RestMethod -Method Post -Uri $requestUrl -Form $form -TimeoutSec 300

if ($Raw) {
    $response | ConvertTo-Json -Depth 12
    exit 0
}

$structure = $response.structure
$summary = $response.summary

[pscustomobject]@{
    filename = $response.filename
    file_type = $response.file_type
    includeOCR = $IncludeOCR
    confirmed = $summary.confirmed_count
    possible = $summary.possible_count
    verdict = $summary.conformance.verdict
    headline = $summary.conformance.headline
    image_count = if ($null -ne $structure) { $structure.image_count } else { $null }
    heading_count = if ($null -ne $structure) { $structure.heading_count } else { $null }
    table_count = if ($null -ne $structure) { $structure.table_count } else { $null }
} | Format-List
