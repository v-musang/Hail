import os

RES = "app/src/main/res"
BASE = "app/src/main/kotlin/com/aistra/hail"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. Pastikan WidgetProvider memakai ikon yang benar
WIDGET_LAYOUT = f"{RES}/layout/widget_freezer.xml"
with open(WIDGET_LAYOUT, "r", encoding="utf-8") as f:
    layout = f.read()

# Ganti ikon dengan nama yang pasti ada (ic_round_frozen bawaan Hail)
if "@drawable/ic_round_frozen" not in layout:
    # Kalau pakai ikon lain, ganti ke ic_round_frozen
    import re
    layout = re.sub(r'android:src="@drawable/[^"]+"', 'android:src="@drawable/ic_round_frozen"', layout)
    write(WIDGET_LAYOUT, layout)
    print("✅ Layout widget: Ikon di-set ke ic_round_frozen")
else:
    print("⏭️ Layout widget: Ikon sudah benar")

# 2. Cek apakah file ic_round_frozen.xml ada
ICON_PATH = f"{RES}/drawable/ic_round_frozen.xml"
if not os.path.exists(ICON_PATH):
    # Kalau hilang, kita bikin ulang ikon salju sederhana
    ICON_XML = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFF"
        android:pathData="M22,11h-4.17l3.24,-3.24l-1.41,-1.42L15,11h-2V9l4.66,-4.66l-1.42,-1.41L13,6.17V2h-2v4.17L7.76,2.93L6.34,4.34L11,9v2H9L4.34,6.34L2.93,7.76L6.17,11H2v2h4.17l-3.24,3.24l1.41,1.42L9,13h2v2l-4.66,4.66l1.42,1.41L11,17.83V22h2v-4.17l3.24,3.24l1.42,-1.41L13,15v-2h2l4.66,4.66l1.41,-1.42L17.83,13H22V11z"/>
</vector>'''
    write(ICON_PATH, ICON_XML)
    print("✅ File ikon ic_round_frozen.xml dibuat")
else:
    print("⏭️ File ikon ic_round_frozen.xml sudah ada")

print("\n🎉 Selesai! Push ke GitHub.")
