import os, re

ACTIVITY_FILE = "app/src/main/kotlin/com/aistra/hail/ui/freezer/FreezerActivity.kt"

with open(ACTIVITY_FILE, "r", encoding="utf-8") as f:
    act = f.read()

# 1. Hapus onBackPressed lama
act = re.sub(r'override fun onBackPressed\(\)\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)

# 2. Ganti logika tombol panah toolbar
old_nav = re.search(r'toolbar\.setNavigationOnClickListener\s*\{.*?\n\s*\}', act, flags=re.DOTALL)
if old_nav:
    act = act.replace(old_nav.group(0), 'toolbar.setNavigationOnClickListener { goHome() }')

# 3. Tambahkan fungsi goHome() baru yang membersihkan task & onBackPressed baru
new_functions = '''
    private fun goHome() {
        val intent = Intent(Intent.ACTION_MAIN)
        intent.addCategory(Intent.CATEGORY_HOME)
        intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
        startActivity(intent)
        finishAffinity()
        overridePendingTransition(0, R.anim.scale_out)
    }

    override fun onBackPressed() {
        goHome()
    }
'''

if "private fun reload()" in act:
    act = act.replace("    private fun reload() {", new_functions + "\n    private fun reload() {")

with open(ACTIVITY_FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write(act)

print("✅ goHome() & onBackPressed() diperbaiki dengan finishAffinity()")
print("\n🎉 Selesai! Push ke GitHub.")
