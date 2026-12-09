import os, re

MANIFEST = "app/src/main/AndroidManifest.xml"

with open(MANIFEST, "r", encoding="utf-8") as f:
    m = f.read()

# 1. HAPUS AutoFreezeService BARU yang salah (yang ada permission BIND_ACCESSIBILITY_SERVICE)
# Kita cari blok <service> yang punya BIND_ACCESSIBILITY_SERVICE
m = re.sub(r'<service\s+android:name="\.widgets\.AutoFreezeService".*?</service>', '', m, flags=re.DOTALL)

# 2. Perbaiki FreezerActivity (hapus parentActivityName yang salah)
m = m.replace('android:name=".ui.freezer.FreezerActivity" android:parentActivityName="android.app.Activity"', 'android:name=".ui.freezer.FreezerActivity"')

# 3. HAPUS file Kotlin AutoFreezeService yang salah (biar gak compile bentrok)
file_service = "app/src/main/kotlin/com/aistra/hail/widgets/AutoFreezeService.kt"
if os.path.exists(file_service):
    os.remove(file_service)
    print("✅ File AutoFreezeService.kt (yang salah) dihapus")

with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
    f.write(m)
print("✅ AndroidManifest.xml dibersihkan dari bentrok")

# 4. Pastikan FreezerActivity punya OnBackPressed biasa
act_file = "app/src/main/kotlin/com/aistra/hail/ui/freezer/FreezerActivity.kt"
if os.path.exists(act_file):
    with open(act_file, "r", encoding="utf-8") as f:
        act = f.read()
    
    # Hapus toolbar.setNavigationOnClickListener yang lama, ganti dengan onBackPressed
    act = act.replace("toolbar.setNavigationOnClickListener { finish() }", "toolbar.setNavigationOnClickListener { onBackPressedDispatcher.onBackPressed() }")
    
    # Tambah override onBackPressed kalau belum ada (opsional, karena finish() udah cukup)
    
    with open(act_file, "w", encoding="utf-8", newline="\n") as f:
        f.write(act)
    print("✅ Tombol back diperbaiki")

