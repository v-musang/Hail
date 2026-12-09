import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"
MANIFEST = "app/src/main/AndroidManifest.xml"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. PERBAIKI LAYOUT TOOLBAR (Beri Jarak Atas & Samping)
LAYOUT_FILE = f"{RES}/layout/activity_freezer.xml"
layout = read(LAYOUT_FILE)

# Ganti bagian Toolbar agar ada margin/padding
layout = layout.replace(
    'android:layout_height="?attr/actionBarSize"\n            android:background="@android:color/transparent"',
    'android:layout_height="?attr/actionBarSize"\n            android:layout_marginTop="16dp"\n            android:layout_marginHorizontal="8dp"\n            android:background="@android:color/transparent"'
)
# Hapus paddingTop 32dp di parent biar nggak dobel
layout = layout.replace('android:paddingTop="32dp"', '')

write(LAYOUT_FILE, layout)
print("✅ Layout activity_freezer.xml: Toolbar diberi jarak")

# 2. BUAT FILE ANIMASI MODERN (Scale + Fade Smooth)
# res/anim/scale_in.xml
write(f"{RES}/anim/scale_in.xml", '''<?xml version="1.0" encoding="utf-8"?>
<set xmlns:android="http://schemas.android.com/apk/res/android">
    <scale
        android:duration="250"
        android:fromXScale="0.85"
        android:fromYScale="0.85"
        android:pivotX="50%"
        android:pivotY="50%"
        android:toXScale="1.0"
        android:toYScale="1.0" />
    <alpha
        android:duration="250"
        android:fromAlpha="0.0"
        android:toAlpha="1.0" />
</set>''')

# res/anim/scale_out.xml
write(f"{RES}/anim/scale_out.xml", '''<?xml version="1.0" encoding="utf-8"?>
<set xmlns:android="http://schemas.android.com/apk/res/android">
    <scale
        android:duration="200"
        android:fromXScale="1.0"
        android:fromYScale="1.0"
        android:pivotX="50%"
        android:pivotY="50%"
        android:toXScale="0.85"
        android:toYScale="0.85" />
    <alpha
        android:duration="200"
        android:fromAlpha="1.0"
        android:toAlpha="0.0" />
</set>''')
print("✅ File animasi scale_in.xml & scale_out.xml dibuat")

# 3. TERAPKAN ANIMASI DI ACTIVITY KOTLIN
ACTIVITY_FILE = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACTIVITY_FILE)

# Tambahkan overridePendingTransition di onCreate setelah setContentView
if "overridePendingTransition(R.anim.scale_in, R.anim.fade_in)" not in act:
    # Cari baris setContentView
    act = act.replace(
        "setContentView(R.layout.activity_freezer)",
        "setContentView(R.layout.activity_freezer)\n        overridePendingTransition(R.anim.scale_in, 0)"
    )

# Tambahkan di fungsi goHome() dan onBackPressed() agar animasi keluarnya smooth
# Kita timpa onBackPressed yang lama (yang cuma finish)
act = act.replace(
    "    override fun onBackPressed() {\n        goHome()\n    }",
    "    override fun onBackPressed() {\n        super.onBackPressed()\n        overridePendingTransition(0, R.anim.scale_out)\n    }"
)
# Tambahkan animasi keluar di finish() (untuk tombol back toolbar)
act = act.replace(
    "        startActivity(intent)\n        finish()\n    }",
    "        startActivity(intent)\n        finish()\n        overridePendingTransition(0, R.anim.scale_out)\n    }"
)

write(ACTIVITY_FILE, act)
print("✅ FreezerActivity.kt: Animasi transisi diterapkan")

print("\n🎉 Selesai! Push ke GitHub.")
