import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. BUAT IKON WIDGET BARU (Anti-Cache)
ICON_SVG = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#1E3A5F"
        android:pathData="M22,11h-4.17l3.24,-3.24l-1.41,-1.42L15,11h-2V9l4.66,-4.66l-1.42,-1.41L13,6.17V2h-2v4.17L7.76,2.93L6.34,4.34L11,9v2H9L4.34,6.34L2.93,7.76L6.17,11H2v2h4.17l-3.24,3.24l1.41,1.42L9,13h2v2l-4.66,4.66l1.42,1.41L11,17.83V22h2v-4.17l3.24,3.24l1.42,-1.41L13,15v-2h2l4.66,4.66l1.41,-1.42L17.83,13H22V11z"/>
</vector>'''
write(f"{RES}/drawable/ic_widget_new.xml", ICON_SVG)

# 2. LAYOUT WIDGET BARU (Kotak Putih Bersih)
LAYOUT_WIDGET = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:background="@drawable/bg_widget_infinix"
    android:padding="8dp">

    <ImageView
        android:layout_width="48dp"
        android:layout_height="48dp"
        android:src="@drawable/ic_widget_new" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer.xml", LAYOUT_WIDGET)

# 3. UPDATE LAYOUT FREEZER (Tambah Tombol '+' Melayang)
LAYOUT_FREEZER = read(f"{RES}/layout/activity_freezer.xml")

# Tambahkan FAB '+' di kiri bawah (sebelum tag penutup CoordinatorLayout)
FAB_ADD = '''
    <com.google.android.material.floatingactionbutton.FloatingActionButton
        android:id="@+id/fab_add_app"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_gravity="bottom|start"
        android:layout_marginBottom="32dp"
        android:layout_marginStart="24dp"
        android:src="@drawable/ic_baseline_add"
        app:backgroundTint="#FFFFFF"
        app:tint="#1E3A5F" />

</androidx.coordinatorlayout.widget.CoordinatorLayout>'''

if 'android:id="@+id/fab_add_app"' not in LAYOUT_FREEZER:
    LAYOUT_FREEZER = LAYOUT_FREEZER.replace('</androidx.coordinatorlayout.widget.CoordinatorLayout>', FAB_ADD)
    write(f"{RES}/layout/activity_freezer.xml", LAYOUT_FREEZER)
    print("✅ Layout Freezer: Tombol '+' ditambahkan di kiri bawah")
else:
    print("⏭️ Tombol '+' sudah ada.")

# 4. UPDATE FREEZER ACTIVITY (Logika Tombol '+')
ACTIVITY_FILE = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACTIVITY_FILE)

# Tambahkan listener untuk fab_add_app
if "fab_add_app" not in act:
    act = act.replace(
        "findViewById<FloatingActionButton>(R.id.fab_freeze_all).setOnClickListener {",
        '''findViewById<FloatingActionButton>(R.id.fab_add_app).setOnClickListener {
            startActivity(Intent(this, AddAppActivity::class.java))
        }

        findViewById<FloatingActionButton>(R.id.fab_freeze_all).setOnClickListener {'''
    )
    write(ACTIVITY_FILE, act)
    print("✅ FreezerActivity: Logika tombol '+' ditambahkan")
else:
    print("⏭️ Logika tombol '+' sudah ada.")

print("\n🎉 Selesai! Push ke GitHub.")
