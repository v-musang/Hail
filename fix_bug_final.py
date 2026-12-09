import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. PERBAIKI LAYOUT ADD APP (Padding Atas)
LAYOUT_ADD = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:paddingTop="32dp"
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
        android:textColorHint="#CCFFFFFF"
        android:inputType="text" />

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

# 2. PERBAIKI ADD APP ACTIVITY (Sync Hapus & Search Ringan)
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

        // Search ringan pakai Handler (delay 300ms)
        searchView.addTextChangedListener(object : TextWatcher {
            private var runnable: Runnable? = null
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                runnable?.let { listView.removeCallbacks(it) }
                runnable = Runnable { updateList() }
                listView.postDelayed(runnable!!, 300)
            }
            override fun afterTextChanged(s: Editable?) {}
        })

        checkBoxSystem.setOnCheckedChangeListener { _, _ -> updateList() }

        // PERBAIKAN LOGIKA SIMPAN: Hapus yang tidak dicentang, Tambah yang dicentang
        findViewById<Button>(R.id.btn_save).setOnClickListener {
            val checkedPkgs = adapter.getCheckedApps()
            CoroutineScope(Dispatchers.IO).launch {
                // 1. Hapus dari Hail jika tidak dicentang di sini
                val currentChecked = HailData.checkedList.map { it.packageName }
                currentChecked.forEach { pkg ->
                    if (pkg !in checkedPkgs && !pkg.contains("com.aistra.hail")) {
                        HailData.removeCheckedApp(pkg)
                    }
                }
                // 2. Tambah ke Hail jika dicentang
                checkedPkgs.forEach {
                    if (!HailData.isChecked(it)) HailData.addCheckedApp(it)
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
            // Simpan status checkbox saat list di-refresh
            checkedPkgs.clear()
            items.forEach { if (HailData.isChecked(it.packageName)) checkedPkgs.add(it.packageName) }
            notifyDataSetChanged()
        }

        fun getCheckedApps() = items.filter { it.packageName in checkedPkgs }.map { it.packageName }

        override fun getCount() = items.size
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int) = position.toLong()

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val view = convertView ?: layoutInflater.inflate(R.layout.item_add_app, parent, false)
            val info = items[position]
            
            view.findViewById<TextView>(R.id.app_name).text = info.loadLabel(packageManager)
            view.findViewById<ImageView>(R.id.app_icon).setImageDrawable(info.loadIcon(packageManager))
            
            val cb = view.findViewById<CheckBox>(R.id.app_checkbox)
            cb.setOnCheckedChangeListener(null) // Hapus listener lama
            cb.isChecked = info.packageName in checkedPkgs
            cb.setOnCheckedChangeListener { _, isChecked ->
                if (isChecked) checkedPkgs.add(info.packageName) else checkedPkgs.remove(info.packageName)
            }
            return view
        }
    }
}
'''
write(f"{BASE}/ui/freezer/AddAppActivity.kt", ACTIVITY_ADD)

print("\n🎉 Selesai! Push ke GitHub.")
