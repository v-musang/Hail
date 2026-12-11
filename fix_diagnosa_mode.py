import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. TAMBAHKAN MENU DI XML
MENU = '''<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto">
    
    <item
        android:id="@+id/action_mode_kerja"
        android:title="Mode Kerja (Siaga)"
        app:showAsAction="never" />
        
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
print("✅ menu_freezer.xml: Menu Mode Kerja & Diagnosa ditambahkan")

# 2. UPDATE FreezerActivity.kt
ACT = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACT)

# Hapus fungsi showDiagnosaDialog lama (biar bersih)
import re
act = re.sub(r'private fun showDiagnosaDialog\(\)\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)

# Tambahkan fungsi showModeDialog & showDiagnosaDialog baru
new_funcs = '''
    private fun showModeDialog() {
        // Baca mode kerja dari HailData (sinkron dengan Pengaturan Hail)
        val currentMode = com.aistra.hail.app.HailData.workingMode
        val modeName = when (currentMode) {
            "dhizuku_hide_suspend" -> "Freezer (No Root)"
            "shizuku_stop" -> "Shizuku - Paksa Berhenti"
            "su_stop" -> "Root - Paksa Berhenti"
            else -> "Siaga"
        }
        // Tampilkan pop-up pilihan (sama seperti di Hail)
        val modes = arrayOf("Siaga", "Freezer (No Root)", "Shizuku - Paksa Berhenti", "Root - Paksa Berhenti")
        val values = arrayOf("default", "dhizuku_hide_suspend", "shizuku_stop", "su_stop")
        val checked = values.indexOf(currentMode).coerceAtLeast(0)
        
        com.google.android.material.dialog.MaterialAlertDialogBuilder(this)
            .setTitle("Pilih Mode Kerja (Saat ini: $modeName)")
            .setSingleChoiceItems(modes, checked) { dialog, which ->
                com.aistra.hail.app.HailData.changeWorkingMode(values[which])
                HUI.showToast("Mode diubah ke: ${modes[which]}")
                dialog.dismiss()
            }
            .setNegativeButton("Batal", null)
            .show()
    }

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
if "private fun goHome() {" in act:
    act = act.replace("private fun goHome() {", new_funcs + "\n    private fun goHome() {")

# Tambahkan handling klik menu
old_menu_handler = '''        if (item.itemId == R.id.action_add_app) {
            startActivity(Intent(this, AddAppActivity::class.java))
            return true
        }'''
new_menu_handler = '''        if (item.itemId == R.id.action_mode_kerja) {
            showModeDialog()
            return true
        }
        if (item.itemId == R.id.action_diagnosa) {
            showDiagnosaDialog()
            return true
        }
        if (item.itemId == R.id.action_add_app) {
            startActivity(Intent(this, AddAppActivity::class.java))
            return true
        }'''
if old_menu_handler in act:
    act = act.replace(old_menu_handler, new_menu_handler)

write(ACT, act)
print("✅ FreezerActivity: Fungsi Mode Kerja (Sinkron) & Diagnosa ditambahkan")

print("\n🎉 Selesai! Push ke GitHub.")
