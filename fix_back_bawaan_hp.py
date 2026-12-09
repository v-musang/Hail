import os

ACTIVITY_FILE = "app/src/main/kotlin/com/aistra/hail/ui/freezer/FreezerActivity.kt"

with open(ACTIVITY_FILE, "r", encoding="utf-8") as f:
    act = f.read()

# Hapus override onBackPressed yang lama (kalau ada)
import re
act = re.sub(r'override fun onBackPressed\(\)\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)

# Tambahkan override onBackPressed yang baru dan PASTI ke Home Screen
new_back = '''
    override fun onBackPressed() {
        val startMain = Intent(Intent.ACTION_MAIN)
        startMain.addCategory(Intent.CATEGORY_HOME)
        startMain.flags = Intent.FLAG_ACTIVITY_NEW_TASK
        startActivity(startMain)
        finish()
        overridePendingTransition(0, R.anim.scale_out)
    }
'''

# Sisipkan tepat sebelum fungsi reload()
if "private fun reload()" in act:
    act = act.replace("    private fun reload() {", new_back + "\n    private fun reload() {")
    with open(ACTIVITY_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(act)
    print("✅ Tombol Back bawaan HP sekarang diarahkan ke Home Screen!")
else:
    print("❌ Fungsi reload() tidak ditemukan. Kirim isi FreezerActivity.kt.")

print("\n🎉 Selesai! Push ke GitHub.")
