import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. TAMBAHKAN MENU "DIAGNOSA PATH" DI MENU XML
MENU = '''<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto">
    
    <item
        android:id="@+id/action_diagnosa"
        android:title="Diagnosa Path App"
        app:showAsAction="never" />
        
    <item
        android:id="@+id/action_add_app"
        android:title="Tambah Aplikasi"
        app:showAsAction="never" />
        
</menu>
'''
write(f"{RES}/menu/menu_freezer.xml", MENU)

# 2. TAMBAHKAN LOGIKA DI FreezerActivity.kt
ACT = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACT)

old_menu = '''        if (item.itemId == R.id.action_add_app) {
            startActivity(Intent(this, AddAppActivity::class.java))
            return true
        }'''

new_menu = '''        if (item.itemId == R.id.action_diagnosa) {
            showDiagnosaDialog()
            return true
        }
        if (item.itemId == R.id.action_add_app) {
            startActivity(Intent(this, AddAppActivity::class.java))
            return true
        }'''

if old_menu in act:
    act = act.replace(old_menu, new_menu)

# Tambahkan fungsi showDiagnosaDialog
if "fun showDiagnosaDialog()" not in act:
    dialog_func = '''
    private fun showDiagnosaDialog() {
        val apps = com.aistra.hail.app.HailData.checkedList.filter { it.applicationInfo != null }
        val sb = StringBuilder()
        apps.take(15).forEach {
            val info = it.applicationInfo!!
            val src = info.sourceDir ?: "unknown"
            sb.append("${it.name}\\nPath: $src\\n\\n")
        }
        com.google.android.material.dialog.MaterialAlertDialogBuilder(this)
            .setTitle("Diagnosa Path (15 Pertama)")
            .setMessage(sb.toString())
            .setPositiveButton("Tutup", null)
            .show()
    }
'''
    act = act.replace("private fun goHome() {", dialog_func + "\n    private fun goHome() {")
    write(ACT, act)
    print("✅ FreezerActivity: Fungsi Diagnosa Path ditambahkan")

print("\n🎉 Selesai! Push ke GitHub.")
