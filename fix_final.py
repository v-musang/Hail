import os, re

GRADLE = "app/build.gradle.kts"
with open(GRADLE, "r", encoding="utf-8") as f:
    content = f.read()

# Cari blok release
pattern = re.compile(r'(release\s*\{)(.*?)(\n\s*\})', re.DOTALL)
match = pattern.search(content)

if not match:
    print("❌ Blok release tidak ditemukan")
    exit(1)

block = match.group(2)

# 1. Hapus blok signingConfig (yang bikin ketergantungan ke signing.properties)
lines = block.split('\n')
new_lines = []
skip = False
for line in lines:
    if 'signingConfig' in line:
        skip = True
    if skip:
        # selesai skip jika ketemu kurung tutup dan bukan di dalam if/else
        if '}' in line and 'else' not in line and '{' not in line:
            skip = False
        continue
    new_lines.append(line)
block = '\n'.join(new_lines)

# 2. Pastikan minify & shrink ada
if 'isMinifyEnabled' not in block:
    block += '\n        isMinifyEnabled = true'
if 'isShrinkResources' not in block:
    block += '\n        isShrinkResources = true'

# 3. Pastikan proguardFiles ada
if 'proguardFiles' not in block:
    block += '\n        proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")'

content = content[:match.start(2)] + block + content[match.end(2):]
with open(GRADLE, "w", encoding="utf-8", newline="\n") as f:
    f.write(content)
print("✅ Selesai. Cek blok release di bawah:")

# Tampilkan hasil
match2 = pattern.search(content)
print("---")
print(match2.group(0) if match2 else "Gagal baca ulang")
print("---")
