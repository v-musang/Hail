import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"
MANIFEST = "app/src/main/AndroidManifest.xml"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. Update Layout Activity (Tambah Menu Titik Tiga)
LAYOUT = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="@drawable/bg_freezer">

    <com.google.android.material.appbar.MaterialToolbar
        android:id="@+id/toolbar"
        android:layout_width="match_parent"
        android:layout_height="?attr/actionBarSize"
        android:background="@android:color/transparent"
        app:title="Freezer"
        app:titleTextColor="#FFFFFF"
        app:navigationIcon="@drawable/ic_back_white"
        app:menu="@menu/menu_freezer" />

    <TextView
        android:id="@+id/freezer_subtitle"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:paddingHorizontal="20dp"
        android:paddingBottom="12dp"
        android:text="Froze 0 app(s)"
        android:textColor="#E0FFFFFF"
        android:textSize="14sp" />

    <GridView
        android:id="@+id/freezer_grid"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:numColumns="3"
        android:horizontalSpacing="12dp"
        android:verticalSpacing="16dp"
        android:padding="16dp"
        android:clipToPadding="false"
        android:stretchMode="columnWidth" />
</LinearLayout>
'''
write(f"{RES}/layout/activity_freezer.xml", LAYOUT)

# 2. Menu Toolbar
MENU = '''<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto">
    <item
        android:id="@+id/action_add_app"
        android:title="Tambah Aplikasi"
        app:showAsAction="never" />
</menu>
'''
write(f"{RES}/menu/menu_freezer.xml", MENU)

# 3. Activity Tambah Aplikasi (Sinkronisasi Hail)
ADD_ACTIVITY = '''package com.aistra.hail.ui.freezer

import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.CheckBox
import android.widget.ImageView
import android.widget.ListView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.aistra.hail.R
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HPackages
import com.google.android.material.appbar.MaterialToolbar
import android.content.pm.ApplicationInfo

class AddAppActivity : AppCompatActivity() {
    private val allApps: List<ApplicationInfo> by lazy { HPackages.getInstalledApplications() }
    private val selectedPkgs = mutableSetOf<String>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_add_app)
        
        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        supportActionBar?.title = "Pilih Aplikasi"
        supportActionBar?.setDisplayHomeAsUpEnabled(true)

        val list = findViewById<ListView>(R.id.app_list)
        list.adapter = object : BaseAdapter() {
            override fun getCount() = allApps.size
            override fun getItem(pos: Int) = allApps[pos]
            override fun getItemId(pos: Int) = pos.toLong()
            override fun getView(pos: Int, v: View?, p: ViewGroup?): View {
                val view = v ?: layoutInflater.inflate(R.layout.item_add_app, p, false)
                val info = allApps[pos]
                view.findViewById<TextView>(R.id.app_name).text = info.loadLabel(packageManager)
                view.findViewById<ImageView>(R.id.app_icon).setImageDrawable(info.loadIcon(packageManager))
                val cb = view.findViewById<CheckBox>(R.id.app_checkbox)
                cb.isChecked = HailData.isChecked(info.packageName)
                cb.setOnCheckedChangeListener { _, isChecked ->
                    if (isChecked) selectedPkgs.add(info.packageName) else selectedPkgs.remove(info.packageName)
                }
                return view
            }
        }

        findViewById<View>(R.id.btn_save).setOnClickListener {
            selectedPkgs.forEach {
                if (!HailData.isChecked(it)) HailData.addCheckedApp(it)
            }
            finish()
        }
    }
}
'''
write(f"{BASE}/ui/freezer/AddAppActivity.kt", ADD_ACTIVITY)

# 4. Auto Freezer Service (Accessibility)
SERVICE = '''package com.aistra.hail.widgets

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityEvent
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData

class AutoFreezeService : AccessibilityService() {
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (event?.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
            val pkg = event.packageName?.toString() ?: return
            if (pkg == "com.android.systemui" || pkg == "com.aistra.hail") return
            
            // Logika: Jika aplikasi terdaftar di Hail, freeze saat keluar
            // (Versi simpel: freeze saat ini juga, nanti bisa diatur)
            if (HailData.isChecked(pkg) && !AppManager.isAppFrozen(pkg)) {
                AppManager.setAppFrozen(pkg, true)
            }
        }
    }
    override fun onInterrupt() {}
}
'''
write(f"{BASE}/widgets/AutoFreezeService.kt", SERVICE)

# 5. Manifest Update
m = read(MANIFEST)
# Update Activity Freezer agar back langsung keluar
m = m.replace('android:name=".ui.freezer.FreezerActivity"', 'android:name=".ui.freezer.FreezerActivity" android:parentActivityName="android.app.Activity"')
# Tambah AddAppActivity
if "AddAppActivity" not in m:
    m = m.replace("</application>", '        <activity android:name=".ui.freezer.AddAppActivity" />\n    </application>')
# Tambah AutoFreezeService
if "AutoFreezeService" not in m:
    m = m.replace("</application>", '''        <service
            android:name=".widgets.AutoFreezeService"
            android:exported="true"
            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE">
            <intent-filter>
                <action android:name="android.accessibilityservice.AccessibilityService" />
            </intent-filter>
            <meta-data
                android:name="android.accessibilityservice"
                android:resource="@xml/auto_freezer_config" />
        </service>\n    </application>''')

with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f: f.write(m)
print("✅ AndroidManifest.xml updated")

# 6. Config Accessibility XML
CFG = '''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:accessibilityFlags="flagDefault"
    android:canRetrieveWindowContent="true"
    android:description="@string/auto_freezer_desc"
    android:notificationTimeout="100" />
'''
write(f"{RES}/xml/auto_freezer_config.xml", CFG)

# 7. Layout untuk AddAppActivity
ADD_LAYOUT = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="@drawable/bg_freezer">
    <com.google.android.material.appbar.MaterialToolbar
        android:id="@+id/toolbar"
        android:layout_width="match_parent"
        android:layout_height="?attr/actionBarSize"
        android:background="@android:color/transparent"
        app:titleTextColor="#FFFFFF" />
    <ListView
        android:id="@+id/app_list"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1" />
    <Button
        android:id="@+id/btn_save"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Simpan"
        android:layout_margin="16dp" />
</LinearLayout>
'''
write(f"{RES}/layout/activity_add_app.xml", ADD_LAYOUT)

# 8. Layout Item Add App
ITEM_ADD = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:padding="12dp"
    android:gravity="center_vertical">
    <ImageView
        android:id="@+id/app_icon"
        android:layout_width="40dp"
        android:layout_height="40dp" />
    <TextView
        android:id="@+id/app_name"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingStart="12dp"
        android:textColor="#FFFFFF" />
    <CheckBox
        android:id="@+id/app_checkbox"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content" />
</LinearLayout>
'''
write(f"{RES}/layout/item_add_app.xml", ITEM_ADD)

print("\n🎉 Selesai! Push ke GitHub.")
