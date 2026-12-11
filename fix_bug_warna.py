import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. PERBAIKI LOGIKA SIMPAN DI AddAppActivity
ADD_FILE = f"{BASE}/ui/freezer/AddAppActivity.kt"
add = read(ADD_FILE)

old_save = '''        findViewById<Button>(R.id.btn_save).setOnClickListener {
            val checkedPkgs = adapter.getCheckedApps()
            CoroutineScope(Dispatchers.IO).launch {
                // 1. Hapus dari Hail jika tidak dicentang di sini
                val currentChecked = HailData.checkedList.map { it.packageName }
                currentChecked.forEach { pkg ->
                    if (pkg !in checkedPkgs && !pkg.contains("com.aistra.hail")) {
                        HailData.removeCheckedApp(pkg)
                    }
                }
                // 2. Tambah ke Hail jika dicentang
                checkedPkgs.forEach {
                    if (!HailData.isChecked(it)) HailData.addCheckedApp(it)
                }
                withContext(Dispatchers.Main) { finish() }
            }
        }'''
new_save = '''        findViewById<Button>(R.id.btn_save).setOnClickListener {
            val checkedPkgs = adapter.getCheckedApps()
            CoroutineScope(Dispatchers.IO).launch {
                // HANYA TAMBAH yang dicentang, JANGAN hapus yang sudah ada
                checkedPkgs.forEach {
                    if (!HailData.isChecked(it)) HailData.addCheckedApp(it)
                }
                withContext(Dispatchers.Main) { finish() }
            }
        }'''
if old_save in add:
    add = add.replace(old_save, new_save)
    write(ADD_FILE, add)
    print("✅ AddAppActivity: Logika simpan diperbaiki (tidak menghapus app lain)")

# 2. TAMBAHKAN INDIKATOR WARNA DI LAYOUT ITEM
LAYOUT_ITEM = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:padding="12dp"
    android:gravity="center_vertical">
    
    <!-- Indikator Warna (Merah/Kuning/Hijau) -->
    <View
        android:id="@+id/color_indicator"
        android:layout_width="6dp"
        android:layout_height="36dp"
        android:layout_marginEnd="12dp"
        android:background="#000000" />

    <ImageView
        android:id="@+id/app_icon"
        android:layout_width="40dp"
        android:layout_height="40dp" />
        
    <TextView
        android:id="@+id/app_name"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingStart="12dp"
        android:textColor="#FFFFFF" />
        
    <CheckBox
        android:id="@+id/app_checkbox"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content" />
</LinearLayout>
'''
write(f"{RES}/layout/item_add_app.xml", LAYOUT_ITEM)
print("✅ Layout item_add_app: Indikator warna ditambahkan")

# 3. UPDATE ADAPTER UNTUK MEWARNAI
ADD_FILE2 = f"{BASE}/ui/freezer/AddAppActivity.kt"
add2 = read(ADD_FILE2)

# Tambahkan logika warna di dalam getView
old_getview = '''            view.findViewById<TextView>(R.id.app_name).text = info.loadLabel(packageManager)
            view.findViewById<ImageView>(R.id.app_icon).setImageDrawable(info.loadIcon(packageManager))
            
            val cb = view.findViewById<CheckBox>(R.id.app_checkbox)'''

new_getview = '''            view.findViewById<TextView>(R.id.app_name).text = info.loadLabel(packageManager)
            view.findViewById<ImageView>(R.id.app_icon).setImageDrawable(info.loadIcon(packageManager))
            
            // Logika Pewarnaan
            val colorView = view.findViewById<View>(R.id.color_indicator)
            val flags = info.flags
            val isPriv = (flags and ApplicationInfo.FLAG_SYSTEM) != 0 && 
                         (info.sourceDir?.contains("/priv-app/") == true)
            val isSys = (flags and ApplicationInfo.FLAG_SYSTEM) != 0 || 
                        (flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            
            when {
                isPriv -> colorView.setBackgroundColor(0xFFFF0000.toInt()) // Merah (Priv)
                isSys -> colorView.setBackgroundColor(0xFFFFD700.toInt())  // Kuning (System)
                else -> colorView.setBackgroundColor(0xFF00FF00.toInt())   // Hijau (User)
            }
            
            val cb = view.findViewById<CheckBox>(R.id.app_checkbox)'''

if old_getview in add2:
    add2 = add2.replace(old_getview, new_getview)
    write(ADD_FILE2, add2)
    print("✅ AddAppActivity: Logika pewarnaan (Merah/Kuning/Hijau) ditambahkan")

print("\n🎉 Selesai! Push ke GitHub.")
