import re

file_path = "ytscanner-v5.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

pattern = re.compile(r"<style>.*?</style>", re.DOTALL)
replacement = "<link rel="stylesheet" href="styles.css">"

new_content = pattern.sub(replacement, content)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(new_content)
