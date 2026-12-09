import os, re

GRADLE_FILE = "app/build.gradle.kts"

if not os.path.isfile(GRADLE_FILE):
    print("❌ File build.gradle.kts tidak ditemukan!")
    exit(1)

with open(GRADLE_FILE, "r", encoding="utf-8") as f:
    content = f.read()

# Cari blok "release { ... }"
pattern = re.compile(r'(release\s*\{)(.*?)(\})', re.DOTALL)
match = pattern.search(content)

if not match:
    print("❌ Blok 'release' tidak ditemukan di build.gradle.kts")
    exit(1)

release_block = match.group(2)

# Cek apakah minify sudah ada
if "minifyEnabled" in release_block:
    print("⏭️ minifyEnabled sudah ada, skip.")
else:
    # Tambahkan minifyEnabled dan shrinkResources
    new_block = release_block + '''
        isMinifyEnabled = true
        isShrinkResources = true
        proguardFiles(
            getDefaultProguardFile("proguard-android-optimize.txt"),
            "proguard-rules.pro"
        )
'''
    content = content[:match.start(2)] + new_block + content[match.end(2):]
    
    with open(GRADLE_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("✅ Berhasil menambahkan minifyEnabled dan shrinkResources ke build.gradle.kts")

