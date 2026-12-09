import os

RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. Kita bikin file ikon BARU dengan nama berbeda (biar cache Poco gak nyangkut)
# Kita ambil path asli ic_round_frozen, tapi warnanya kita kasih Biru Tua (#1E3A5F)
ICON_PATH = f"{RES}/drawable/ic_freezer_final.xml"
ICON_XML = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#1E3A5F"
        android:pathData="M22,11h-4.17l3.24,-3.24l-1.41,-1.42L15,11h-2V9l4.66,-4.66l-1.42,-1.41L13,6.17V2h-2v4.17L7.76,2.93L6.34,4.34L11,9v2H9L4.34,6.34L2.93,7.76L6.17,11H2v2h4.17l-3.24,3.24l1.41,1.42L9,13h2v2l-4.66,4.66l1.42,1.41L11,17.83V22h2v-4.17l3.24,3.24l1.42,-1.41L13,15v-2h2l4.66,4.66l1.41,-1.42L17.83,13H22V11z"/>
</vector>'''
write(ICON_PATH, ICON_XML)

# 2. Layout Widget pakai ikon baru ini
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
        android:src="@drawable/ic_freezer_final" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer_final.xml", LAYOUT_WIDGET)

print("✅ Ikon 'ic_freezer_final.xml' dibuat dengan warna biru tua!")
