import subprocess, os

html = open('paper_card_editor.html', encoding='utf-8').read()
# Replace default template with A
html_a = html.replace("let currentTemplate = 'B';", "let currentTemplate = 'A'; window.addEventListener('DOMContentLoaded', () => setTemplate('A'));")
with open('tools/test_type_a.html', 'w', encoding='utf-8') as f:
    f.write(html_a)

out_path = r'C:\Users\pshyu\.gemini\antigravity\brain\90308072-c840-4aae-9a8e-acf47a12716f\editor_type_a_screenshot.png'
cmd = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless',
    '--disable-gpu',
    '--virtual-time-budget=2000',
    '--window-size=1600,1050',
    f'--screenshot={out_path}',
    'file:///d:/coding/Wedding/tools/test_type_a.html'
]
subprocess.run(cmd, capture_output=True, text=True)
print('Done Type A screenshot:', os.path.exists(out_path))

