import os, re

ACTIVITY_FILE = "app/src/main/kotlin/com/aistra/hail/ui/freezer/FreezerActivity.kt"

with open(ACTIVITY_FILE, "r", encoding="utf-8") as f:
    act = f.read()

# 1. Perbaiki Logika Klik Biasa
# Cari blok setOnItemClickListener
old_click = re.search(r'grid\.setOnItemClickListener\s*\{.*?\n\s*\}', act, flags=re.DOTALL)

new_click = '''grid.setOnItemClickListener { _, _, pos, _ ->
            // Cek apakah item yang diklik adalah string "ADD_BUTTON" (tombol +)
            val item = adapter.getItem(pos)
            if (item == "ADD_BUTTON") {
                startActivity(Intent(this, AddAppActivity::class.java))
                return@setOnItemClickListener
            }
            
            // Jika bukan tombol +, maka itu AppInfo (aplikasi)
            val info = item as com.aistra.hail.app.AppInfo
            if (info.applicationInfo == null) return@setOnItemClickListener
            
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(info.packageName)
                if (frozen) AppManager.setAppFrozen(info.packageName, false)
                runOnUiThread {
                    reload()
                    packageManager.getLaunchIntentForPackage(info.packageName)?.let { startActivity(it) }
                }
            }
        }'''

if old_click:
    act = act.replace(old_click.group(0), new_click)

# 2. Perbaiki Logika Tekan Lama (Long Press)
old_long = re.search(r'grid\.setOnItemLongClickListener\s*\{.*?\n\s*\}', act, flags=re.DOTALL)

new_long = '''grid.setOnItemLongClickListener { _, _, pos, _ ->
            val item = adapter.getItem(pos)
            if (item == "ADD_BUTTON") return@setOnItemLongClickListener true
            
            val info = item as com.aistra.hail.app.AppInfo
            val isFrozen = AppManager.isAppFrozen(info.packageName)
            
            MaterialAlertDialogBuilder(this)
                .setTitle(info.name)
                .setItems(arrayOf(
                    if (isFrozen) "Lepaskan (Unfreeze)" else "Bekukan (Freeze)",
                    "Hapus dari daftar"
                )) { _, which ->
                    when (which) {
                        0 -> {
                            CoroutineScope(Dispatchers.IO).launch {
                                AppManager.setAppFrozen(info.packageName, !isFrozen)
                                runOnUiThread { reload() }
                            }
                        }
                        1 -> {
                            HailData.removeCheckedApp(info.packageName)
                            reload()
                        }
                    }
                }.show()
            true
        }'''

if old_long:
    act = act.replace(old_long.group(0), new_long)

with open(ACTIVITY_FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write(act)

print("✅ Logika Klik & Tekan Lama diperbaiki (Anti-Salah Klik)!")
print("\n🎉 Selesai! Push ke GitHub.")
