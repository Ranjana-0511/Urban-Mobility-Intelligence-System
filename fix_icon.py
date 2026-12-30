from pathlib import Path

file = Path("dashboards/mobility_dashboard.py")
content = file.read_text(encoding="utf-8")

content = content.replace("â—ˆ", "◆")

file.write_text(content, encoding="utf-8")

print("Sidebar icon corrected!")
