import markdown
import os

md_path = r"D:\vinoth\money_manager\PROJECT_BLUEPRINT.md"
html_path = r"D:\vinoth\money_manager\MyWealthPilot_Blueprint_v1.1.0.html"

with open(md_path, "r", encoding="utf-8") as f:
    md_content = f.read()

html_body = markdown.markdown(md_content, extensions=["tables", "fenced_code", "codehilite"])

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>MyWealthPilot — Project Blueprint v1.1.0</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

body {{
    font-family: 'Inter', -apple-system, sans-serif;
    color: #2d3436;
    line-height: 1.7;
    max-width: 900px;
    margin: 40px auto;
    padding: 0 30px;
    font-size: 13px;
}}

h1 {{
    color: #6C5CE7;
    font-size: 26px;
    border-bottom: 3px solid #6C5CE7;
    padding-bottom: 10px;
    margin-top: 0;
}}

h2 {{
    color: #2d3436;
    font-size: 18px;
    border-bottom: 2px solid #e9ecef;
    padding-bottom: 6px;
    margin-top: 36px;
    page-break-after: avoid;
}}

h3 {{
    color: #6C5CE7;
    font-size: 14px;
    margin-top: 24px;
    page-break-after: avoid;
}}

table {{
    border-collapse: collapse;
    width: 100%;
    margin: 14px 0;
    font-size: 12px;
    page-break-inside: avoid;
}}

th {{
    background: #6C5CE7;
    color: white;
    padding: 8px 12px;
    text-align: left;
    font-weight: 600;
    font-size: 11px;
}}

td {{
    padding: 6px 12px;
    border: 1px solid #e9ecef;
    vertical-align: top;
}}

tr:nth-child(even) {{
    background: #f8f9fa;
}}

code {{
    background: #f1f0ff;
    color: #6C5CE7;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 12px;
    font-family: 'Consolas', 'Courier New', monospace;
}}

pre {{
    background: #1a1a2e;
    color: #cdd6f4;
    padding: 16px 20px;
    border-radius: 10px;
    font-size: 12px;
    line-height: 1.6;
    overflow-x: auto;
    page-break-inside: avoid;
}}

pre code {{
    background: none;
    color: inherit;
    padding: 0;
}}

strong {{
    color: #2d3436;
}}

hr {{
    border: none;
    border-top: 1px solid #e9ecef;
    margin: 28px 0;
}}

ul, ol {{
    padding-left: 22px;
}}

li {{
    margin-bottom: 4px;
}}

p {{
    margin: 8px 0;
}}

/* Print styles */
@media print {{
    body {{
        margin: 0;
        padding: 20px;
        font-size: 11px;
    }}
    h1 {{ font-size: 22px; }}
    h2 {{ font-size: 15px; margin-top: 24px; }}
    h3 {{ font-size: 12px; }}
    table {{ font-size: 10px; }}
    th {{ font-size: 10px; padding: 5px 8px; }}
    td {{ padding: 4px 8px; }}
    pre {{ font-size: 10px; padding: 10px 14px; }}
    code {{ font-size: 10px; }}

    @page {{
        size: A4;
        margin: 1.5cm;
    }}
}}

.print-btn {{
    position: fixed;
    bottom: 24px;
    right: 24px;
    background: #6C5CE7;
    color: white;
    border: none;
    padding: 12px 24px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 16px rgba(108,92,231,0.4);
    z-index: 100;
    font-family: 'Inter', sans-serif;
}}
.print-btn:hover {{
    background: #5A4BD1;
}}
@media print {{
    .print-btn {{ display: none; }}
}}
</style>
</head>
<body>
{html_body}
<button class="print-btn" onclick="window.print()">📄 Save as PDF</button>
</body>
</html>"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Blueprint created: {html_path}")
print("Opening in browser — click 'Save as PDF' button or use Ctrl+P > Save as PDF")
