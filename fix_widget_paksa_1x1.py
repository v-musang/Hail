import os

RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. Hapus file background lama yang bikin kotak biru
if os.path.exists(f"{RES}/drawable/bg_widget_infinix.xml"):
    os.remove(f"{RES}/drawable/bg_widget_infinix.xml")
    print("🗑️ Dihapus: bg_widget_infinix.xml (penyebab kotak biru)")

# 2. Buat Layout Widget yang 100% Baru (Pakai Gradasi Biru Tua, Ikon Putih)
# Kita pakai nama file baru biar Poco nggak nge-cache
LAYOUT_BARU = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:background="#1E3A5F" 
    android:padding="8dp">

    <ImageView
        android:layout_width="48dp"
        android:layout_height="48dp"
        android:src="@drawable/ic_widget_new"
        android:tint="#FFFFFF" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer_final.xml", LAYOUT_BARU)

# 3. Arahkan WidgetProvider ke Layout Baru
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

print("\n🎉 Selesai! Push ke GitHub.")
