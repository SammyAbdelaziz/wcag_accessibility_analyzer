"""
Convert AZURE_SME_ARCHITECTURE_BRIEF.html to PDF using Playwright.
Simple, no external dependencies beyond playwright (which is available).
"""
import subprocess
import sys
import asyncio
import os

async def convert_html_to_pdf():
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("Installing playwright...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "playwright"])
        from playwright.async_api import async_playwright

    html_file = "AZURE_SME_ARCHITECTURE_BRIEF.html"
    pdf_file = "AZURE_SME_ARCHITECTURE_BRIEF.pdf"

    print(f"Converting {html_file} to {pdf_file}...")
    
    try:
        async with async_playwright() as p:
            # Use chromium browser
            browser = await p.chromium.launch()
            page = await p.chromium.launch_persistent_context(
                user_data_dir=None,
                headless=True
            ) if False else None
            
            # Create a regular browser and page
            browser = await p.chromium.launch()
            page = await browser.new_page()
            
            # Load the HTML file
            file_path = f"file:///{os.path.abspath(html_file).replace(chr(92), '/')}"
            print(f"  Loading: {file_path}")
            
            await page.goto(file_path, wait_until="networkidle")
            
            # Save as PDF with nice defaults
            await page.pdf(
                path=pdf_file,
                format="A4",
                margin={
                    "top": "0.5in",
                    "right": "0.5in",
                    "bottom": "0.5in",
                    "left": "0.5in"
                },
                print_background=True
            )
            
            await browser.close()
            
        print(f"✓ Successfully created: {pdf_file}")
        
        # Show file size
        size = os.path.getsize(pdf_file)
        print(f"  File size: {size:,} bytes")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

# Run the async function
asyncio.run(convert_html_to_pdf())
