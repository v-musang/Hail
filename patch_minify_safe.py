import re

GRADLE = "app/build.gradle.kts"
with open(GRADLE, "r", encoding="utf-8") as f:
    content = f.read()

start = content.find("release {")
if start == -1:
    print("❌ release { tidak ditemukan"); exit(1)

i = start + len("release {")
depth = 1
while i < len(content) and depth > 0:
    if content[i] == '{': depth += 1
    elif content[i] == '}': depth -= 1
    i += 1
end = i
release_block = content[start:end]

if "isMinifyEnabled" in release_block:
    print("⏭️ isMinifyEnabled sudah ada, skip")
else:
    insert = "\n            isMinifyEnabled = true\n            isShrinkResources = true"
    new_block = release_block.replace("release {", "release {" + insert, 1)
    content = content[:start] + new_block + content[end:]
    with open(GRADLE, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("✅ isMinifyEnabled + isShrinkResources ditambahkan dengan aman")

# Tampilkan blok release hasil
start2 = content.find("release {")
i2 = start2 + len("release {")
depth2 = 1
while i2 < len(content) and depth2 > 0:
    if content[i2] == '{': depth2 += 1
    elif content[i2] == '}': depth2 -= 1
    i2 += 1
print("\n--- Blok release ---")
print(content[start2:i2])
