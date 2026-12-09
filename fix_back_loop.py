import os

ACTIVITY_FILE = "app/src/main/kotlin/com/aistra/hail/ui/freezer/FreezerActivity.kt"

with open(ACTIVITY_FILE, "r", encoding="utf-8") as f:
    act = f.read()

# 1. Tambahkan import yang dibutuhkan untuk Intent & Task
if "import android.content.Intent" not in act:
    act = act.replace(
        "import android.os.Bundle",
        "import android.content.Intent\nimport android.os.Bundle"
    )

# 2. Timpa logika tombol Back (panah kiri atas) & tombol back HP
# Cari blok onCreate dan ganti setNavigationOnClickListener
old_nav = 'toolbar.setNavigationOnClickListener { onBackPressedDispatcher.onBackPressed() }'
new_nav = '''toolbar.setNavigationOnClickListener { 
            goHome() 
        }'''

if old_nav in act:
    act = act.replace(old_nav, new_nav)
    print("✅ Tombol panah Back di-update")
else:
    # Fallback kalau formatnya beda
    import re
    act = re.sub(r'toolbar\.setNavigationOnClickListener\s*\{[^\}]+\}', 'toolbar.setNavigationOnClickListener { goHome() }', act)
    print("✅ Tombol panah Back di-update (fallback)")

# 3. Tambahkan fungsi goHome() dan override onBackPressed di dalam class FreezerActivity
# Kita sisipkan sebelum fungsi reload()
insert_func = '''
    // Fungsi untuk keluar ke Home Screen HP dan membersihkan stack Hail
    private fun goHome() {
        val intent = Intent(Intent.ACTION_MAIN)
        intent.addCategory(Intent.CATEGORY_HOME)
        intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
        startActivity(intent)
        finish()
    }

    // Override tombol Back fisik/gestur HP
    override fun onBackPressed() {
        goHome()
    }

    private fun reload() {'''

act = act.replace("    private fun reload() {", insert_func)

with open(ACTIVITY_FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write(act)

print("✅ Fungsi goHome() dan onBackPressed() ditambahkan")
print("\n🎉 Selesai! Push ke GitHub.")
