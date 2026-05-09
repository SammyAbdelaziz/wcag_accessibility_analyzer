# Simplified: Extract accessibility info from PPTX via Office COM
param([string]$PptxPath = "C:\Users\sabdelaziz\Desktop\agents\wcag-poc\data\uploads\5dea22d2-Sample_Slides_for_Agent_Testing.pptx")

if (-not (Test-Path $PptxPath)) {
    Write-Error "File not found: $PptxPath"
    exit 1
}

try {
    $pptApp = New-Object -ComObject PowerPoint.Application
    $pptApp.Visible = $false
    Write-Host "[+] PowerPoint COM object created"
    
    $pres = $pptApp.Presentations.Open((Get-Item $PptxPath).FullName)
    Write-Host "[+] Opened: $($pres.Name), Slides: $($pres.Slides.Count)"
    
    $findings = @{
        filename = (Split-Path $PptxPath -Leaf)
        office_object_model_inspection = @()
    }
    
    # Check document properties
    $docTitle = $pres.SlideShowSettings.Title
    if (-not $docTitle -or $docTitle -eq "") {
        $findings.office_object_model_inspection += @{
            category = "Document Properties"
            issue = "Presentation title is empty or missing"
            wcag = "2.4.2"
        }
    }
    
    # Check each slide
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $slide = $pres.Slides.Item($i)
        
        # Check for images without alt text
        foreach ($shape in $slide.Shapes) {
            # Type 14 = Picture
            if ($shape.Type -eq 14) {
                $altText = $shape.AlternativeText
                if (-not $altText -or $altText -eq "") {
                    $findings.office_object_model_inspection += @{
                        slide = "Slide $i"
                        category = "Non-text Content"
                        issue = "Image '$($shape.Name)' missing alt text"
                        wcag = "1.1.1"
                    }
                }
            }
        }
    }
    
    # Output as JSON
    $findings | ConvertTo-Json -Depth 10 | Write-Host
    
    # Cleanup
    $pres.Close()
    $pptApp.Quit()
    
} catch {
    Write-Error "Error: $_"
    exit 1
}
