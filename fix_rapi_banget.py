import os, re

RES = "app/src/main/res"
BASE = "app/src/main/kotlin/com/aistra/hail"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. PERBAIKI UKURAN WIDGET BIAR KOTAK SEMPURNA (1x1)
INFO_WIDGET = '''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:initialLayout="@layout/widget_freezer_final"
    android:minWidth="60dp"
    android:minHeight="60dp"
    android:resizeMode="none"
    android:updatePeriodMillis="0"
    android:widgetCategory="home_screen" />
'''
write(f"{RES}/xml/widget_freezer_info.xml", INFO_WIDGET)

# 2. PERBAIKI LAYOUT WIDGET (Hapus padding aneh, pastikan kotak)
LAYOUT_WIDGET = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:background="@drawable/bg_widget_infinix">

    <ImageView
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:src="@drawable/ic_round_frozen" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer_final.xml", LAYOUT_WIDGET)

# 3. PERBAIKI JARAK TITIK TIGA & PANAH BACK DI LAYAR FREEZER
ACTIVITY_LAYOUT = f"{RES}/layout/activity_freezer.xml"
layout = read(ACTIVITY_LAYOUT)

# Ganti margin toolbar biar lebih ke tengah
layout = layout.replace(
    'android:layout_marginHorizontal="8dp"',
    'android:layout_marginHorizontal="16dp"' # Geser 16dp dari pinggir
)
write(ACTIVITY_LAYOUT, layout)

print("\n🎉 Selesai! Push ke GitHub.")
