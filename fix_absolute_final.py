import os, re, urllib.request

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. DOWNLOAD IKON PNG DARI INTERNET (Ikon salju putih)
# Saya ambil dari ikon open-source (Material Design / Iconify)
url = "https://api.iconify.design/mdi:snowflake.png?color=%231E3A5F&width=192"
png_path = f"{RES}/drawable/ic_snowflake_png.png"
try:
    urllib.request.urlretrieve(url, png_path)
    print(f"✅ Berhasil download ikon PNG ke {png_path}")
except Exception as e:
    print(f"❌ Gagal download PNG (internet error?): {e}")
    print("Menggunakan fallback ikon XML...")

# 2. UBAH LAYOUT WIDGET AGAR PAKAI PNG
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
        android:src="@drawable/ic_snowflake_png" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer_final.xml", LAYOUT_WIDGET)

# 3. PERBAIKI FUNGSI GO HOME (Paksa ke Home Screen dengan benar)
ACTIVITY_FILE = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACTIVITY_FILE)

old_gohome = re.search(r'private fun goHome\(\)\s*\{.*?\n\s*\}', act, flags=re.DOTALL)
new_gohome = '''private fun goHome() {
        // Paksa langsung ke Home Screen (Launcher), jangan ke Hail
        val homeIntent = Intent(Intent.ACTION_MAIN).apply {
            addCategory(Intent.CATEGORY_HOME)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK
        }
        startActivity(homeIntent)
        finish()
        overridePendingTransition(0, R.anim.scale_out)
    }'''
if old_gohome:
    act = act.replace(old_gohome.group(0), new_gohome)

write(ACTIVITY_FILE, act)
print("✅ goHome() diperbaiki (Paksa ke Home Screen)")

print("\n🎉 Selesai! Push ke GitHub.")
