from pathlib import Path

file = Path("dashboards/mobility_dashboard.py")
content = file.read_text(encoding="utf-8-sig")

content = content.replace("Â·", "·")
content = content.replace("â€“", "–")
content = content.replace("â€”", "—")
content = content.replace("â€™", "’")
content = content.replace("â€œ", "“")
content = content.replace("â€\x9d", "”")

file.write_text(content, encoding="utf-8")

print("Encoding repair completed!")
