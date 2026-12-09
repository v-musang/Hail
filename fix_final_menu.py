import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# ==========================================
# 1. PERBAIKI FREEZER ACTIVITY (Menu Tekan Lama)
# ==========================================
ACTIVITY_FILE = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACTIVITY_FILE)

# Pola lama yang mau diganti (Menu Bekukan sederhana)
old_menu_pattern = re.compile(
    r'grid\.setOnItemLongClickListener\s*\{.*?\n\s*true\s*\n\s*\}',
    re.DOTALL
)

# Kode menu baru (Bekukan/Lepaskan & Hapus dari Daftar)
new_menu_code = '''grid.setOnItemLongClickListener { _, _, pos, _ ->
            val info = adapter.items[pos]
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

if old_menu_pattern.search(act):
    act = old_menu_pattern.sub(new_menu_code, act)
    write(ACTIVITY_FILE, act)
    print("✅ FreezerActivity.kt: Menu Tekan Lama diperbarui (Bekukan/Lepaskan/Hapus)")
else:
    print("⚠️ Pola menu lama tidak ditemukan. Mungkin sudah diubah manual.")

# ==========================================
# 2. PERBAIKI LAYOUT FAB (Geser Posisi)
# ==========================================
LAYOUT_FILE = f"{RES}/layout/activity_freezer.xml"
layout = read(LAYOUT_FILE)

# Ganti margin FAB biar agak ke atas & kiri
old_margin = 'android:layout_margin="24dp"'
new_margin = 'android:layout_marginBottom="80dp"\n        android:layout_marginEnd="32dp"'

if old_margin in layout:
    layout = layout.replace(old_margin, new_margin)
    write(LAYOUT_FILE, layout)
    print("✅ activity_freezer.xml: Posisi FAB digeser ke atas & kiri")
else:
    print("⚠️ Margin FAB tidak ditemukan, mungkin sudah diubah.")

print("\n🎉 Selesai! Push ke GitHub.")
