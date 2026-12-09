import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. PERBAIKI LAYOUT WIDGET (Pakai Ikon Asli Hail)
LAYOUT_WIDGET = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:background="@drawable/bg_widget_infinix">

    <ImageView
        android:layout_width="48dp"
        android:layout_height="48dp"
        android:src="@drawable/ic_round_frozen" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer_final.xml", LAYOUT_WIDGET)

# 2. PERBAIKI FUNGSI goHome() (Jangan Hancurkan Task Hail)
ACTIVITY_FILE = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACTIVITY_FILE)

# Ganti goHome() lama dengan yang baru
old_gohome = re.search(r'private fun goHome\(\)\s*\{.*?\n\s*\}', act, flags=re.DOTALL)
new_gohome = '''private fun goHome() {
        // Cukup tutup activity ini, jangan hancurkan Hail
        finish()
        overridePendingTransition(0, R.anim.scale_out)
    }'''
if old_gohome:
    act = act.replace(old_gohome.group(0), new_gohome)

# Perbaiki OnBackPressedCallback agar panggil goHome (finish)
# Biarkan callback yang lama, karena sudah panggil goHome()
write(ACTIVITY_FILE, act)
print("✅ FreezerActivity: Back hanya finish() (tidak restart Hail)")

print("\n🎉 Selesai! Push ke GitHub.")
