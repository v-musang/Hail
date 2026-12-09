import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. FIX BACK BUTTON (Pakai OnBackPressedCallback)
ACTIVITY_FILE = f"{BASE}/ui/freezer/FreezerActivity.kt"
act = read(ACTIVITY_FILE)

# Hapus onBackPressed() lama
act = re.sub(r'override fun onBackPressed\(\)\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)

# Hapus semua setNavigationOnClickListener lama
act = re.sub(r'toolbar\.setNavigationOnClickListener\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)

# Tambahkan OnBackPressedCallback di dalam onCreate (setelah setSupportActionBar)
back_callback_code = '''
        // FIX ANDROID 13+: Pakai OnBackPressedCallback
        onBackPressedDispatcher.addCallback(this, object : androidx.activity.OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                goHome()
            }
        })
        toolbar.setNavigationOnClickListener { goHome() }
'''

# Sisipkan setelah setSupportActionBar(toolbar)
act = act.replace(
    "setSupportActionBar(toolbar)",
    "setSupportActionBar(toolbar)\n" + back_callback_code
)

# Pastikan fungsi goHome() ada dan bersih
go_home_func = '''
    private fun goHome() {
        val intent = Intent(Intent.ACTION_MAIN)
        intent.addCategory(Intent.CATEGORY_HOME)
        intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
        startActivity(intent)
        finishAffinity()
        overridePendingTransition(0, R.anim.scale_out)
    }
'''
# Hapus goHome lama, tambah yang baru
act = re.sub(r'private fun goHome\(\)\s*\{.*?\n\s*\}', '', act, flags=re.DOTALL)
act = act.replace("    private fun reload() {", go_home_func + "\n    private fun reload() {")

write(ACTIVITY_FILE, act)
print("✅ Back Button: Pakai OnBackPressedCallback (Fix Android 13+)")

# 2. FIX WIDGET ICON (Ganti Layout Widget & Paksa Ikon)
# Timpa file layout widget pakai ikon yang lebih tebal & jelas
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
        android:src="@drawable/ic_round_frozen"
        android:tint="#FFFFFF" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer_final.xml", LAYOUT_WIDGET)

# Pastikan ikon ic_round_frozen berwarna PUTIH (karena widget background biru)
ICON_ROUND = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFF"
        android:pathData="M22,11h-4.17l3.24,-3.24l-1.41,-1.42L15,11h-2V9l4.66,-4.66l-1.42,-1.41L13,6.17V2h-2v4.17L7.76,2.93L6.34,4.34L11,9v2H9L4.34,6.34L2.93,7.76L6.17,11H2v2h4.17l-3.24,3.24l1.41,1.42L9,13h2v2l-4.66,4.66l1.42,1.41L11,17.83V22h2v-4.17l3.24,3.24l1.42,-1.41L13,15v-2h2l4.66,4.66l1.41,-1.42L17.83,13H22V11z"/>
</vector>'''
write(f"{RES}/drawable/ic_round_frozen.xml", ICON_ROUND)
print("✅ Widget Icon: Layout & Ikon diperbarui (putih tebal)")

print("\n🎉 Selesai! Push ke GitHub.")
