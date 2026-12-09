import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. HAPUS TOMBOL FAB (+) DARI LAYOUT FREEZER
layout_freezer_path = f"{RES}/layout/activity_freezer.xml"
layout = read(layout_freezer_path)
# Hapus blok FloatingActionButton yang ID-nya fab_add_app
layout = re.sub(r'<com\.google\.android\.material\.floatingactionbutton\.FloatingActionButton\s+android:id="@\+id/fab_add_app".*?/>', '', layout, flags=re.DOTALL)
write(layout_freezer_path, layout)

# 2. UBAH LAYOUT WIDGET JADI KOTAK KAKU (Fixed Size)
layout_widget_path = f"{RES}/layout/widget_freezer_final.xml"
layout_widget = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="60dp"
    android:layout_height="60dp"
    android:orientation="vertical"
    android:gravity="center"
    android:background="@drawable/bg_widget_infinix"
    android:padding="8dp">

    <ImageView
        android:layout_width="32dp"
        android:layout_height="32dp"
        android:src="@drawable/ic_widget_new"
        android:tint="#1E3A5F" />
</LinearLayout>
'''
write(layout_widget_path, layout_widget)

# 3. UBAH LOGIKA ADAPTER (Tombol "+" di dalam Grid)
act_path = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(act_path)

# Hapus listener FAB add_app
act = re.sub(r'findViewById<FloatingActionButton>\(R\.id\.fab_add_app\)\.setOnClickListener\s*\{.*?\}', '', act, flags=re.DOTALL)

# Ubah logika Adapter agar nambah 1 slot di akhir (untuk tombol +)
old_getCount = "override fun getCount() = items.size"
new_getCount = "override fun getCount() = items.size + 1 // +1 untuk tombol Tambah"

old_getView = '''        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            val info = items[position]'''

new_getView = '''        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            
            // Jika posisi terakhir, tampilkan tombol "+"
            if (position == items.size) {
                val icon = v.findViewById<ImageView>(R.id.freezer_icon)
                val name = v.findViewById<TextView>(R.id.freezer_name)
                val badge = v.findViewById<TextView>(R.id.freezer_badge)
                
                // Pakai ikon tambah bawaan Android
                icon.setImageResource(android.R.drawable.ic_input_add)
                name.text = "Tambah"
                badge.visibility = View.GONE
                v.alpha = 1f
                
                // Klik tombol "+" untuk buka AddAppActivity
                v.setOnClickListener { 
                    startActivity(Intent(this@FreezerActivity, AddAppActivity::class.java))
                }
                return v
            }

            // Logika normal untuk aplikasi
            val info = items[position]'''

if old_getCount in act and old_getView in act:
    act = act.replace(old_getCount, new_getCount)
    act = act.replace(old_getView, new_getView)
    write(act_path, act)
    print("✅ FreezerActivity.kt: Tombol '+' sekarang ada di dalam Grid!")
else:
    print("⚠️ Pola adapter tidak ditemukan. Mungkin sudah diubah.")

print("\n🎉 Selesai! Push ke GitHub.")
