import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. PERBAIKI LAYOUT FREEZER (Padding & Warna)
LAYOUT_FREEZER = '''<?xml version="1.0" encoding="utf-8"?>
<androidx.coordinatorlayout.widget.CoordinatorLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/bg_freezer">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:orientation="vertical"
        android:paddingTop="32dp"> <!-- Padding agar tidak mepet status bar -->

        <com.google.android.material.appbar.MaterialToolbar
            android:id="@+id/toolbar"
            android:layout_width="match_parent"
            android:layout_height="?attr/actionBarSize"
            android:background="@android:color/transparent"
            app:navigationIcon="@drawable/ic_back_white"
            app:title="Freezer"
            app:titleTextColor="#FFFFFF"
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
            android:numColumns="4"
            android:horizontalSpacing="8dp"
            android:verticalSpacing="12dp"
            android:padding="16dp"
            android:clipToPadding="false"
            android:stretchMode="columnWidth" />
    </LinearLayout>

    <com.google.android.material.floatingactionbutton.FloatingActionButton
        android:id="@+id/fab_freeze_all"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_gravity="bottom|end"
        android:layout_margin="24dp"
        android:src="@drawable/ic_round_frozen"
        app:backgroundTint="#FFFFFF"
        app:tint="#1E3A5F" />

</androidx.coordinatorlayout.widget.CoordinatorLayout>
'''
write(f"{RES}/layout/activity_freezer.xml", LAYOUT_FREEZER)

# 2. FREEZER ACTIVITY (Sinkronisasi Akurat)
ACTIVITY_FREEZER = '''package com.aistra.hail.ui.freezer

import android.content.Intent
import android.os.Bundle
import android.view.Menu
import android.view.MenuItem
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.GridView
import android.widget.ImageView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.aistra.hail.R
import com.aistra.hail.app.AppInfo
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HUI
import com.google.android.material.appbar.MaterialToolbar
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.google.android.material.floatingactionbutton.FloatingActionButton
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class FreezerActivity : AppCompatActivity() {
    private lateinit var grid: GridView
    private lateinit var subtitle: TextView
    private val adapter = FreezerAdapter()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_freezer)
        
        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        toolbar.setNavigationOnClickListener { onBackPressedDispatcher.onBackPressed() }

        subtitle = findViewById(R.id.freezer_subtitle)
        grid = findViewById(R.id.freezer_grid)
        grid.adapter = adapter

        findViewById<FloatingActionButton>(R.id.fab_freeze_all).setOnClickListener {
            CoroutineScope(Dispatchers.IO).launch {
                val appsToFreeze = adapter.items.filter { !AppManager.isAppFrozen(it.packageName) }
                if (appsToFreeze.isEmpty()) {
                    runOnUiThread { HUI.showToast("Semua aplikasi sudah dibekukan!") }
                    return@launch
                }
                var count = 0
                appsToFreeze.forEach {
                    if (AppManager.setAppFrozen(it.packageName, true)) count++
                }
                runOnUiThread {
                    HUI.showToast("$count aplikasi dibekukan")
                    reload()
                }
            }
        }

        grid.setOnItemClickListener { _, _, pos, _ ->
            val info = adapter.items[pos]
            if (info.applicationInfo == null) return@setOnItemClickListener
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(info.packageName)
                if (frozen) AppManager.setAppFrozen(info.packageName, false)
                runOnUiThread {
                    reload()
                    packageManager.getLaunchIntentForPackage(info.packageName)?.let { startActivity(it) }
                }
            }
        }

        grid.setOnItemLongClickListener { _, _, pos, _ ->
            val info = adapter.items[pos]
            MaterialAlertDialogBuilder(this)
                .setTitle(info.name)
                .setMessage("Bekukan aplikasi ini?")
                .setPositiveButton("Bekukan") { _, _ ->
                    CoroutineScope(Dispatchers.IO).launch {
                        AppManager.setAppFrozen(info.packageName, true)
                        runOnUiThread { HUI.showToast(R.string.msg_freeze, info.name); reload() }
                    }
                }.setNegativeButton("Batal", null).show()
            true
        }
        reload()
    }

    override fun onCreateOptionsMenu(menu: Menu): Boolean {
        menuInflater.inflate(R.menu.menu_freezer, menu)
        return true
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        if (item.itemId == R.id.action_add_app) {
            startActivity(Intent(this, AddAppActivity::class.java))
            return true
        }
        return super.onOptionsItemSelected(item)
    }

    override fun onResume() {
        super.onResume()
        reload()
    }

    private fun reload() {
        // Hanya ambil yang ada di checkedList (yang sudah di-pin/centang di Hail)
        adapter.items = HailData.checkedList.filter { it.applicationInfo != null }
        adapter.notifyDataSetChanged()
        val total = adapter.items.size
        val frozen = adapter.items.count { AppManager.isAppFrozen(it.packageName) }
        subtitle.text = "Froze $frozen app(s) dari $total"
    }

    private inner class FreezerAdapter : BaseAdapter() {
        var items: List<AppInfo> = emptyList()
        override fun getCount() = items.size
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int) = position.toLong()
        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            val info = items[position]
            val icon = v.findViewById<ImageView>(R.id.freezer_icon)
            val name = v.findViewById<TextView>(R.id.freezer_name)
            val badge = v.findViewById<TextView>(R.id.freezer_badge)
            info.applicationInfo?.let { icon.setImageDrawable(it.loadIcon(packageManager)) }
            name.text = info.name
            val frozen = AppManager.isAppFrozen(info.packageName)
            badge.visibility = if (frozen) View.VISIBLE else View.GONE
            v.alpha = if (frozen) 0.6f else 1f
            return v
        }
    }
}
'''
write(f"{BASE}/ui/freezer/FreezerActivity.kt", ACTIVITY_FREEZER)

# 3. ADD APP ACTIVITY (Dengan Search & Filter System/User)
ACTIVITY_ADD = '''package com.aistra.hail.ui.freezer

import android.content.pm.ApplicationInfo
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.view.View
import android.view.ViewGroup
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import com.aistra.hail.R
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HPackages
import com.google.android.material.appbar.MaterialToolbar
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class AddAppActivity : AppCompatActivity() {
    private var allApps: List<ApplicationInfo> = emptyList()
    private var filteredApps: List<ApplicationInfo> = emptyList()
    private lateinit var adapter: AppAdapter
    private lateinit var searchView: EditText
    private lateinit var checkBoxSystem: CheckBox
    private lateinit var listView: ListView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_add_app)
        
        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        supportActionBar?.title = "Pilih Aplikasi"
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        toolbar.setNavigationOnClickListener { finish() }

        searchView = findViewById(R.id.search_app)
        checkBoxSystem = findViewById(R.id.checkbox_system)
        listView = findViewById(R.id.app_list)

        adapter = AppAdapter()
        listView.adapter = adapter

        // Load data di background
        CoroutineScope(Dispatchers.IO).launch {
            allApps = HPackages.getInstalledApplications().sortedBy { it.loadLabel(packageManager).toString().lowercase() }
            withContext(Dispatchers.Main) {
                updateList()
            }
        }

        searchView.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) { updateList() }
            override fun afterTextChanged(s: Editable?) {}
        })

        checkBoxSystem.setOnCheckedChangeListener { _, _ -> updateList() }

        findViewById<Button>(R.id.btn_save).setOnClickListener {
            val checked = adapter.getCheckedApps()
            CoroutineScope(Dispatchers.IO).launch {
                checked.forEach {
                    if (!HailData.isChecked(it.packageName)) HailData.addCheckedApp(it.packageName)
                }
                withContext(Dispatchers.Main) { finish() }
            }
        }
    }

    private fun updateList() {
        val query = searchView.text.toString().lowercase()
        val showSystem = checkBoxSystem.isChecked
        
        filteredApps = allApps.filter { app ->
            val isSystem = (app.flags and ApplicationInfo.FLAG_SYSTEM) != 0
            val matchesSystem = if (showSystem) true else !isSystem
            val matchesQuery = app.loadLabel(packageManager).toString().lowercase().contains(query) || app.packageName.contains(query)
            matchesSystem && matchesQuery
        }
        adapter.updateData(filteredApps)
    }

    private inner class AppAdapter : BaseAdapter() {
        private var items: List<ApplicationInfo> = emptyList()
        private val checkedPkgs = mutableSetOf<String>()

        fun updateData(newItems: List<ApplicationInfo>) {
            items = newItems
            notifyDataSetChanged()
        }

        fun getCheckedApps() = items.filter { it.packageName in checkedPkgs }

        override fun getCount() = items.size
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int) = position.toLong()

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val view = convertView ?: layoutInflater.inflate(R.layout.item_add_app, parent, false)
            val info = items[position]
            
            view.findViewById<TextView>(R.id.app_name).text = info.loadLabel(packageManager)
            view.findViewById<ImageView>(R.id.app_icon).setImageDrawable(info.loadIcon(packageManager))
            
            val cb = view.findViewById<CheckBox>(R.id.app_checkbox)
            cb.isChecked = HailData.isChecked(info.packageName) || info.packageName in checkedPkgs
            cb.setOnCheckedChangeListener { _, isChecked ->
                if (isChecked) checkedPkgs.add(info.packageName) else checkedPkgs.remove(info.packageName)
            }
            return view
        }
    }
}
'''
write(f"{BASE}/ui/freezer/AddAppActivity.kt", ACTIVITY_ADD)

# 4. LAYOUT ADD APP (Tambah Search & Checkbox System)
LAYOUT_ADD = '''<?xml version="1.0" encoding="utf-8"?>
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
        app:titleTextColor="#FFFFFF"
        app:navigationIcon="@drawable/ic_back_white" />

    <EditText
        android:id="@+id/search_app"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_margin="16dp"
        android:background="#33FFFFFF"
        android:hint="Cari aplikasi..."
        android:padding="12dp"
        android:textColor="#FFFFFF"
        android:textColorHint="#CCFFFFFF" />

    <CheckBox
        android:id="@+id/checkbox_system"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginHorizontal="16dp"
        android:text="Tampilkan Aplikasi Sistem"
        android:textColor="#FFFFFF" />

    <ListView
        android:id="@+id/app_list"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:divider="@null"
        android:padding="8dp" />

    <Button
        android:id="@+id/btn_save"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_margin="16dp"
        android:text="Simpan"
        android:backgroundTint="#FFFFFF"
        android:textColor="#1E3A5F" />
</LinearLayout>
'''
write(f"{RES}/layout/activity_add_app.xml", LAYOUT_ADD)

print("\n🎉 Selesai! Push ke GitHub.")
