import os
import sys
import codecs
import time
import markdown
import win32com.client

md_file = sys.argv[1]
pdf_file = sys.argv[2]
html_file = md_file + '.html'

print(f"Reading markdown from {md_file}...")
with codecs.open(md_file, mode="r", encoding="utf-8") as f:
    text = f.read()

# Make image URLs compatible with Word HTML
text = text.replace("file:///C:/", "C:/")

# Extract HTML via markdown
html = markdown.markdown(text, extensions=['fenced_code', 'tables'])

styled_html = f"""
<html>
<head>
<style>
body {{ font-family: Calibri, sans-serif; font-size: 11pt; padding: 20px; }}
pre {{ background-color: #f4f4f4; padding: 10px; border-radius: 4px; font-family: Consolas, monospace; font-size: 9pt; white-space: pre-wrap; }}
code {{ font-family: Consolas, monospace; background-color: #f4f4f4; padding: 2px 4px; }}
h1, h2, h3 {{ color: #2c3e50; }}
img {{ max-width: 100%; height: auto; border: 1px solid #ddd; }}
</style>
</head>
<body>
{html}
</body>
</html>
"""

print(f"Writing temporary HTML to {html_file}...")
with codecs.open(html_file, "w", encoding="utf-8", errors="xmlcharrefreplace") as f:
    f.write(styled_html)

try:
    print("Starting MS Word via COM interface...")
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    
    print(f"Opening HTML file in Word: {os.path.abspath(html_file)}...")
    doc = word.Documents.Open(os.path.abspath(html_file))
    
    time.sleep(2)
    
    print(f"Saving as PDF: {os.path.abspath(pdf_file)}...")
    doc.SaveAs(os.path.abspath(pdf_file), FileFormat=17) # 17 is wdFormatPDF
    
    print("Closing document...")
    doc.Close()
    
    print("Quitting Word...")
    word.Quit()
    
    print(f"SUCCESS! Created {pdf_file}")
except Exception as e:
    print(f"FAILED: {e}")
finally:
    try:
        if os.path.exists(html_file):
            os.remove(html_file)
    except:
        pass
