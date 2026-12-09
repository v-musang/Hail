import os, re

ACTIVITY_FILE = "app/src/main/kotlin/com/aistra/hail/ui/freezer/FreezerActivity.kt"

with open(ACTIVITY_FILE, "r", encoding="utf-8") as f:
    act = f.read()

# 1. Hapus goHome() lama yang bikin restart
act = re.sub(r'private fun goHome\(\)\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)

# 2. Buat fungsi baru: Cukup panggil onBackPressedDispatcher yang normal
# Tapi kita hilangkan paksaan pindah task.
new_gohome = '''
    private fun goHome() {
        // Panggil finish() biasa. Ini akan menghapus layar Freezer dari tumpukan,
        // dan otomatis mengembalikan kamu ke layar Hail sebelumnya (Tab Beranda/Daftar).
        finish()
        overridePendingTransition(0, R.anim.scale_out)
    }
'''
act = act.replace("    private fun reload() {", new_gohome + "\n    private fun reload() {")

# 3. Pastikan OnBackPressedCallback memanggil goHome()
# (Biarkan seperti yang sudah ada, karena isinya memanggil goHome())

with open(ACTIVITY_FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write(act)

print("✅ Back sekarang hanya menutup Freezer, tidak bunuh Launcher!")
