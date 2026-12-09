import os

MENU_FILE = "app/src/main/res/menu/menu_freezer.xml"
ACTIVITY_FILE = "app/src/main/kotlin/com/aistra/hail/ui/freezer/FreezerActivity.kt"

def write(p, c):
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. Tambahkan item "Freeze All" ke menu
MENU_XML = '''<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto">
    <item
        android:id="@+id/action_freeze_all"
        android:title="Freeze All ❄"
        app:showAsAction="never" />
    <item
        android:id="@+id/action_add_app"
        android:title="Tambah Aplikasi"
        app:showAsAction="never" />
</menu>
'''
write(MENU_FILE, MENU_XML)

# 2. Update FreezerActivity.kt untuk handle klik menu "Freeze All"
with open(ACTIVITY_FILE, "r", encoding="utf-8") as f:
    act = f.read()

# Tambahkan logika di onOptionsItemSelected
if "action_freeze_all" not in act:
    # Cari blok onOptionsItemSelected
    old_selected = '''    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        if (item.itemId == R.id.action_add_app) {
            startActivity(Intent(this, AddAppActivity::class.java))
            return true
        }
        return super.onOptionsItemSelected(item)
    }'''
    
    new_selected = '''    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        when (item.itemId) {
            R.id.action_add_app -> {
                startActivity(Intent(this, AddAppActivity::class.java))
                return true
            }
            R.id.action_freeze_all -> {
                CoroutineScope(Dispatchers.IO).launch {
                    val appsToFreeze = adapter.items.filter { !AppManager.isAppFrozen(it.packageName) }
                    if (appsToFreeze.isEmpty()) {
                        runOnUiThread { HUI.showToast("Semua aplikasi sudah dibekukan!") }
                        return@launch
                    }
                    var count = 0
                    appsToFreeze.forEach {
                        if (AppManager.setAppFrozen(it.packageName, true)) count++
                    }
                    runOnUiThread {
                        HUI.showToast("$count aplikasi berhasil dibekukan")
                        reload()
                    }
                }
                return true
            }
        }
        return super.onOptionsItemSelected(item)
    }'''
    
    if old_selected in act:
        act = act.replace(old_selected, new_selected)
        write(ACTIVITY_FILE, act)
    else:
        print("⚠️ Pola onOptionsItemSelected tidak cocok persis, mencoba pendekatan lain...")
        # Fallback: cari berdasarkan baris
        if "if (item.itemId == R.id.action_add_app) {" in act:
            act = act.replace(
                'if (item.itemId == R.id.action_add_app) {',
                'if (item.itemId == R.id.action_freeze_all) {\n' +
                '            CoroutineScope(Dispatchers.IO).launch {\n' +
                '                val appsToFreeze = adapter.items.filter { !AppManager.isAppFrozen(it.packageName) }\n' +
                '                if (appsToFreeze.isEmpty()) {\n' +
                '                    runOnUiThread { HUI.showToast("Semua aplikasi sudah dibekukan!") }\n' +
                '                    return@launch\n' +
                '                }\n' +
                '                var count = 0\n' +
                '                appsToFreeze.forEach {\n' +
                '                    if (AppManager.setAppFrozen(it.packageName, true)) count++\n' +
                '                }\n' +
                '                runOnUiThread {\n' +
                '                    HUI.showToast("$count aplikasi berhasil dibekukan")\n' +
                '                    reload()\n' +
                '                }\n' +
                '            }\n' +
                '            return true\n' +
                '        }\n' +
                '        if (item.itemId == R.id.action_add_app) {'
            )
            write(ACTIVITY_FILE, act)
        else:
            print("❌ Gagal menemukan blok untuk disisipi. Kirim isi FreezerActivity.kt bagian onOptionsItemSelected.")
