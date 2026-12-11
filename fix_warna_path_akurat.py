import os

BASE = "app/src/main/kotlin/com/aistra/hail"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. UPDATE FreezerFragment.kt (Warna Path Akurat & Buka Filter Priv-App)
FRAG = f"{BASE}/ui/freezer/FreezerFragment.kt"
frag = read(FRAG)

# Ganti logika reload() agar TIDAK menyembunyikan Priv-App
old_reload = '''    private fun reload() {
        val all = HailData.checkedList.filter { it.applicationInfo != null }
        val filtered = all.filter {
            val flags = it.applicationInfo!!.flags
            // Filter: Priv-App (merah) TIDAK dimasukkan ke tab manapun, biar aman
            val sourceDir = it.applicationInfo!!.sourceDir ?: ""
            val isPriv = sourceDir.contains("/priv-app/")
            if (isPriv) return@filter false // Sembunyikan Priv-App dari kedua tab
            
            val isSys = (flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (flags and android.content.pm.ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            if (isSystem) isSys else !isSys
        }
        adapter.items = filtered
        adapter.notifyDataSetChanged()
    }'''
new_reload = '''    private fun reload() {
        val all = HailData.checkedList.filter { it.applicationInfo != null }
        val filtered = all.filter {
            val flags = it.applicationInfo!!.flags
            val sourceDir = it.applicationInfo!!.sourceDir ?: ""
            val isSys = (flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (flags and android.content.pm.ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            if (isSystem) isSys else !isSys
        }
        adapter.items = filtered
        adapter.notifyDataSetChanged()
    }'''
if old_reload in frag:
    frag = frag.replace(old_reload, new_reload)

# Ganti logika warna di getView
old_color = '''            // Warna: Hijau (User), Kuning (System)
            val flags = info.applicationInfo?.flags ?: 0
            val isSys = (flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM) != 0 || 
                        (flags and android.content.pm.ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            if (isSys) colorBar.setBackgroundColor(0xFFFFD700.toInt()) else colorBar.setBackgroundColor(0xFF00FF00.toInt())'''
            
new_color = '''            // Warna berdasarkan folder path (spesifik)
            val sourceDir = info.applicationInfo?.sourceDir ?: ""
            when {
                // Merah (Priv-App) - semua folder priv-app
                sourceDir.contains("/system/priv-app/") ||
                sourceDir.contains("/system_ext/priv-app/") ||
                sourceDir.contains("/product/priv-app/") ||
                sourceDir.contains("/vendor/priv-app/") -> colorBar.setBackgroundColor(0xFFFF0000.toInt())
                
                // Kuning (System biasa)
                sourceDir.contains("/system/app/") ||
                sourceDir.contains("/system_ext/app/") ||
                sourceDir.contains("/product/app/") ||
                sourceDir.contains("/vendor/app/") -> colorBar.setBackgroundColor(0xFFFFD700.toInt())
                
                // Hijau (User)
                else -> colorBar.setBackgroundColor(0xFF00FF00.toInt())
            }'''
            
if old_color in frag:
    frag = frag.replace(old_color, new_color)

write(FRAG, frag)
print("✅ FreezerFragment: Warna path akurat & filter Priv-App dibuka")

# 2. UPDATE AddAppActivity.kt (Warna Path Akurat)
ADD = f"{BASE}/ui/freezer/AddAppActivity.kt"
add = read(ADD)

old_color_add = '''            val colorView = view.findViewById<View>(R.id.color_indicator)
            val flags = info.flags
            val sourceDir = info.sourceDir ?: ""
            val isPriv = (flags and ApplicationInfo.FLAG_SYSTEM) != 0 &&
                         (info.sourceDir?.contains("/priv-app/") == true)
            val isSys = (flags and ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0

            when {
                isPriv -> colorView.setBackgroundColor(0xFFFF0000.toInt()) // Merah (Priv)
                isSys -> colorView.setBackgroundColor(0xFFFFD700.toInt())  // Kuning (System)
                else -> colorView.setBackgroundColor(0xFF00FF00.toInt())   // Hijau (User)
            }'''
            
new_color_add = '''            val colorView = view.findViewById<View>(R.id.color_indicator)
            val sourceDir = info.sourceDir ?: ""
            when {
                // Merah (Priv-App)
                sourceDir.contains("/system/priv-app/") ||
                sourceDir.contains("/system_ext/priv-app/") ||
                sourceDir.contains("/product/priv-app/") ||
                sourceDir.contains("/vendor/priv-app/") -> colorView.setBackgroundColor(0xFFFF0000.toInt())
                
                // Kuning (System biasa)
                sourceDir.contains("/system/app/") ||
                sourceDir.contains("/system_ext/app/") ||
                sourceDir.contains("/product/app/") ||
                sourceDir.contains("/vendor/app/") -> colorView.setBackgroundColor(0xFFFFD700.toInt())
                
                // Hijau (User)
                else -> colorView.setBackgroundColor(0xFF00FF00.toInt())
            }'''
            
if old_color_add in add:
    add = add.replace(old_color_add, new_color_add)
    write(ADD, add)
    print("✅ AddAppActivity: Warna path akurat")
else:
    print("⚠️ Pola warna di AddAppActivity tidak cocok, cek manual.")

print("\n🎉 Selesai! Push ke GitHub.")
