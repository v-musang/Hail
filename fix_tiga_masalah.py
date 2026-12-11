import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. HAPUS DIAGNOSA DARI MENU (biar nggak bug/nggak berguna)
MENU = '''<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto">
    
    <item
        android:id="@+id/action_mode_kerja"
        android:title="Mode Kerja"
        app:showAsAction="never" />
        
    <item
        android:id="@+id/action_add_app"
        android:title="Tambah Aplikasi (Semua)"
        app:showAsAction="never" />
        
</menu>
'''
write(f"{RES}/menu/menu_freezer.xml", MENU)
print("✅ menu_freezer.xml: Diagnosa dihapus, Tambah Aplikasi (Semua) ditambahkan")

# 2. UPDATE FreezerActivity.kt (Hapus showDiagnosaDialog & panggil AddApp dengan mode 'all')
ACT = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACT)

# Hapus fungsi showDiagnosaDialog
act = re.sub(r'private fun showDiagnosaDialog\(\)\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)
# Hapus handler diagnosa
act = act.replace('''R.id.action_diagnosa -> {
                showDiagnosaDialog()
                return true
            }''', '')

# Ubah pemanggilan action_add_app agar mengirim extra "all" = true
act = act.replace(
    'R.id.action_add_app -> {\n                startActivity(Intent(this, AddAppActivity::class.java))',
    'R.id.action_add_app -> {\n                startActivity(Intent(this, AddAppActivity::class.java).putExtra("all", true))'
)

write(ACT, act)
print("✅ FreezerActivity: Diagnosa dihapus, AddApp mode 'all' ditambahkan")

# 3. UPDATE AddAppActivity (Tangkap extra "all" = true, tampilkan semua)
ADD = f"{BASE}/ui/freezer/AddAppActivity.kt"
add = read(ADD)

# Tambahkan variabel isAllMode
if "var isAllMode" not in add:
    add = add.replace(
        "private var isSystemMode = false",
        "private var isSystemMode = false\n    private var isAllMode = false"
    )
    add = add.replace(
        "isSystemMode = intent.getBooleanExtra(\"isSystem\", false)",
        "isSystemMode = intent.getBooleanExtra(\"isSystem\", false)\n        isAllMode = intent.getBooleanExtra(\"all\", false)"
    )

# Ubah filter agar kalau isAllMode=true, tampilkan semua
old_filter = '''            val isSys = (app.flags and ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (app.flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            val matchesSystem = if (isSystemMode) isSys else !isSys'''
new_filter = '''            val isSys = (app.flags and ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (app.flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            val matchesSystem = if (isAllMode) true else if (isSystemMode) isSys else !isSys'''
if old_filter in add:
    add = add.replace(old_filter, new_filter)
    write(ADD, add)
    print("✅ AddAppActivity: Mode 'all' (tampilkan semua) ditambahkan")
else:
    print("⚠️ Pola filter AddApp tidak cocok, cek manual.")

# 4. PERBAIKI WARNA PRIV-APP YANG DI-UPDATE (Poco Launcher)
# Pakai logika: kalau di /priv-app/ ATAU (isSystemFlag DAN isUpdatedSystemFlag), anggap Priv-App
FRAG = f"{BASE}/ui/freezer/FreezerFragment.kt"
frag = read(FRAG)

old_color = '''            when {
                // Merah: Priv-App (System + di folder priv-app)
                isSystemFlag && sourceDir.contains("/priv-app/") -> colorBar.setBackgroundColor(0xFFFF0000.toInt())
                
                // Kuning: System App
                isSystemFlag || isUpdatedSystemFlag -> colorBar.setBackgroundColor(0xFFFFD700.toInt())
                
                // Hijau: User App
                else -> colorBar.setBackgroundColor(0xFF00FF00.toInt())
            }'''
            
new_color = '''            when {
                // Merah: Priv-App (System + di folder priv-app)
                // ATAU System + Updated System (misal Poco Launcher yang di-update lewat GetApps)
                (isSystemFlag && sourceDir.contains("/priv-app/")) ||
                (isSystemFlag && isUpdatedSystemFlag) -> colorBar.setBackgroundColor(0xFFFF0000.toInt())
                
                // Kuning: System App
                isSystemFlag || isUpdatedSystemFlag -> colorBar.setBackgroundColor(0xFFFFD700.toInt())
                
                // Hijau: User App
                else -> colorBar.setBackgroundColor(0xFF00FF00.toInt())
            }'''
            
if old_color in frag:
    frag = frag.replace(old_color, new_color)
    write(FRAG, frag)
    print("✅ FreezerFragment: Warna Priv-App akurat (termasuk yang di-update)")
else:
    print("⚠️ Pola warna FreezerFragment tidak cocok, cek manual.")

print("\n🎉 Selesai! Push ke GitHub.")
