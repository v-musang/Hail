import os, re

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. UPDATE FreezerFragment (Kirim parameter isSystem ke AddAppActivity)
FRAG = read(f"{BASE}/ui/freezer/FreezerFragment.kt")
# Ganti pemanggilan Intent AddAppActivity dengan membawa extra
FRAG = FRAG.replace(
    "startActivity(Intent(requireContext(), AddAppActivity::class.java))",
    "startActivity(Intent(requireContext(), AddAppActivity::class.java).putExtra(\"isSystem\", isSystem))"
)
write(f"{BASE}/ui/freezer/FreezerFragment.kt", FRAG)
print("✅ FreezerFragment: Kirim parameter isSystem ke AddApp")

# 2. UPDATE AddAppActivity (Filter Otomatis & Hapus Checkbox)
ADD_APP = read(f"{BASE}/ui/freezer/AddAppActivity.kt")

# Baca nilai intent "isSystem"
if "val isSystemMode" not in ADD_APP:
    ADD_APP = ADD_APP.replace(
        "class AddAppActivity : AppCompatActivity() {",
        "class AddAppActivity : AppCompatActivity() {\n    private var isSystemMode = false"
    )
    ADD_APP = ADD_APP.replace(
        "override fun onCreate(savedInstanceState: Bundle?) {",
        "override fun onCreate(savedInstanceState: Bundle?) {\n        isSystemMode = intent.getBooleanExtra(\"isSystem\", false)"
    )

# Hapus referensi ke checkbox_system (biar nggak crash)
ADD_APP = ADD_APP.replace("checkBoxSystem = findViewById(R.id.checkbox_system)", "")
ADD_APP = ADD_APP.replace("checkBoxSystem.setOnCheckedChangeListener { _, _ -> updateList() }", "")

# Ubah logika updateList agar filter otomatis
old_filter = """        val showSystem = checkBoxSystem.isChecked
        
        filteredApps = allApps.filter { app ->
            val isSystem = (app.flags and ApplicationInfo.FLAG_SYSTEM) != 0
            val matchesSystem = if (showSystem) true else !isSystem
            val matchesQuery = app.loadLabel(packageManager).toString().lowercase().contains(query) || app.packageName.contains(query)
            matchesSystem && matchesQuery
        }"""
new_filter = """        filteredApps = allApps.filter { app ->
            val isSys = (app.flags and ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (app.flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            val matchesSystem = if (isSystemMode) isSys else !isSys
            val matchesQuery = app.loadLabel(packageManager).toString().lowercase().contains(query) || app.packageName.contains(query)
            matchesSystem && matchesQuery
        }"""
if old_filter in ADD_APP:
    ADD_APP = ADD_APP.replace(old_filter, new_filter)

# Hapus TextView/CheckBox di Layout (biar rapi)
LAYOUT_ADD = read(f"{RES}/layout/activity_add_app.xml")
if "checkbox_system" in LAYOUT_ADD:
    # Hapus CheckBox dari layout
    LAYOUT_ADD = re.sub(r'<CheckBox\s+android:id="@\+id/checkbox_system".*?/>', '', LAYOUT_ADD, flags=re.DOTALL)
    write(f"{RES}/layout/activity_add_app.xml", LAYOUT_ADD)
    print("✅ layout activity_add_app: CheckBox dihapus")

write(f"{BASE}/ui/freezer/AddAppActivity.kt", ADD_APP)
print("✅ AddAppActivity: Filter otomatis berdasarkan isSystemMode")

# 3. UPDATE FreezerActivity (Ubah Menu Settings jadi Dialog)
ACT = read(f"{BASE}/ui/freezer/FreezerActivity.kt")

old_menu = '''if (item.itemId == R.id.action_settings) {
            startActivity(Intent(this, com.aistra.hail.ui.settings.SettingsFragment::class.java))
            return true
        }'''
new_menu = '''if (item.itemId == R.id.action_settings) {
            showModeDialog()
            return true
        }'''
if old_menu in ACT:
    ACT = ACT.replace(old_menu, new_menu)

# Tambahkan fungsi showModeDialog
if "fun showModeDialog()" not in ACT:
    dialog_func = '''
    private fun showModeDialog() {
        val modes = arrayOf("Freezer (No Root)", "Shizuku (Paksa Berhenti)", "Root (Paksa Berhenti)")
        val values = arrayOf("dhizuku_hide_suspend", "shizuku_stop", "su_stop")
        val currentMode = com.aistra.hail.app.HailData.workingMode
        val checkedItem = values.indexOf(currentMode).coerceAtLeast(0)
        
        com.google.android.material.dialog.MaterialAlertDialogBuilder(this)
            .setTitle("Pilih Mode Kerja")
            .setSingleChoiceItems(modes, checkedItem) { dialog, which ->
                com.aistra.hail.app.HailData.changeWorkingMode(values[which])
                HUI.showToast("Mode kerja diubah ke: ${modes[which]}")
                dialog.dismiss()
            }
            .setNegativeButton("Batal", null)
            .show()
    }
'''
    ACT = ACT.replace("private fun goHome() {", dialog_func + "\n    private fun goHome() {")
    write(f"{BASE}/ui/freezer/FreezerActivity.kt", ACT)
    print("✅ FreezerActivity: Dialog Mode Kerja ditambahkan")

print("\n🎉 Selesai! Push ke GitHub.")
