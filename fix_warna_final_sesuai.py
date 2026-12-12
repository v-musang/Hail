import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. UPDATE FreezerFragment.kt
FRAG = f"{BASE}/ui/freezer/FreezerFragment.kt"
frag = read(FRAG)

old_color = re.search(r'// Warna\n.*?else -> colorBar\.setBackgroundColor\(0xFF00FF00\.toInt\(\)\)\n            \}', frag, flags=re.DOTALL)
new_color = '''// Warna: Merah (Priv-App), Kuning (System Updated), Hijau (System Biasa & User)
            val appInfo = info.applicationInfo
            val flags = appInfo?.flags ?: 0
            val sourceDir = appInfo?.sourceDir ?: ""
            val isSystemFlag = (flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM) != 0
            val isUpdatedSystemFlag = (flags and android.content.pm.ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            when {
                // Merah: Priv-App (di folder priv-app)
                sourceDir.contains("/priv-app/") -> colorBar.setBackgroundColor(0xFFFF0000.toInt())
                // Kuning: System App yang di-update
                isUpdatedSystemFlag -> colorBar.setBackgroundColor(0xFFFFD700.toInt())
                // Hijau: System biasa & User
                else -> colorBar.setBackgroundColor(0xFF00FF00.toInt())
            }'''
            
if old_color:
    frag = frag[:old_color.start()] + new_color + frag[old_color.end():]
    write(FRAG, frag)
    print("✅ FreezerFragment: Warna sesuai aturan (Merah/Kuning/Hijau)")
else:
    print("⚠️ Pola warna FreezerFragment tidak cocok, cek manual.")

# 2. UPDATE AddAppActivity.kt
ADD = f"{BASE}/ui/freezer/AddAppActivity.kt"
add = read(ADD)

old_color_add = re.search(r'// Warna\n.*?else -> colorView\.setBackgroundColor\(0xFF00FF00\.toInt\(\)\)\n            \}', add, flags=re.DOTALL)
new_color_add = '''// Warna: Merah (Priv-App), Kuning (System Updated), Hijau (System Biasa & User)
            val colorView = view.findViewById<View>(R.id.color_indicator)
            val sourceDir = info.sourceDir ?: ""
            val flags = info.flags
            val isSystemFlag = (flags and ApplicationInfo.FLAG_SYSTEM) != 0
            val isUpdatedSystemFlag = (flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            
            when {
                // Merah: Priv-App
                sourceDir.contains("/priv-app/") -> colorView.setBackgroundColor(0xFFFF0000.toInt())
                // Kuning: System Updated
                isUpdatedSystemFlag -> colorView.setBackgroundColor(0xFFFFD700.toInt())
                // Hijau: System Biasa & User
                else -> colorView.setBackgroundColor(0xFF00FF00.toInt())
            }'''
            
if old_color_add:
    add = add[:old_color_add.start()] + new_color_add + add[old_color_add.end():]
    write(ADD, add)
    print("✅ AddAppActivity: Warna sesuai aturan (Merah/Kuning/Hijau)")
else:
    print("⚠️ Pola warna AddAppActivity tidak cocok, cek manual.")

print("\n🎉 Selesai! Push ke GitHub.")
