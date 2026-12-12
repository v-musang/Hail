package com.aistra.hail.ui.freezer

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
    private lateinit var listView: ListView
    private var isSystemMode = false
    private var isAllMode = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_add_app)
        
        isSystemMode = intent.getBooleanExtra("isSystem", false)
        isAllMode = intent.getBooleanExtra("all", false)

        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        supportActionBar?.title = "Pilih Aplikasi"
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        toolbar.setNavigationOnClickListener { finish() }

        searchView = findViewById(R.id.search_app)
        listView = findViewById(R.id.app_list)

        adapter = AppAdapter()
        listView.adapter = adapter

        CoroutineScope(Dispatchers.IO).launch {
            allApps = HPackages.getInstalledApplications().sortedBy { it.loadLabel(packageManager).toString().lowercase() }
            withContext(Dispatchers.Main) { updateList() }
        }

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

        findViewById<Button>(R.id.btn_save).setOnClickListener {
            val checkedPkgs = adapter.getCheckedApps()
            val allShownPkgs = adapter.getAllPackageNames()
            CoroutineScope(Dispatchers.IO).launch {
                // 1. Hapus yang TIDAK dicentang
                allShownPkgs.forEach { pkg ->
                    if (pkg !in checkedPkgs && HailData.isChecked(pkg)) {
                        HailData.removeCheckedApp(pkg)
                    }
                }
                // 2. Tambah yang dicentang
                checkedPkgs.forEach {
                    if (!HailData.isChecked(it)) HailData.addCheckedApp(it)
                }
                withContext(Dispatchers.Main) { finish() }
            }
        }
    }

    private fun updateList() {
        val query = searchView.text.toString().lowercase()
        
        filteredApps = allApps.filter { app ->
            val isSys = (app.flags and ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (app.flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            val matchesSystem = if (isAllMode) true else if (isSystemMode) isSys else !isSys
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
            checkedPkgs.clear()
            items.forEach { if (HailData.isChecked(it.packageName)) checkedPkgs.add(it.packageName) }
            notifyDataSetChanged()
        }

        fun getAllPackageNames() = items.map { it.packageName }

        fun getCheckedApps() = items.filter { it.packageName in checkedPkgs }.map { it.packageName }

        override fun getCount() = items.size
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int) = position.toLong()

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val view = convertView ?: layoutInflater.inflate(R.layout.item_add_app, parent, false)
            val info = items[position]

            view.findViewById<TextView>(R.id.app_name).text = info.loadLabel(packageManager)
            view.findViewById<ImageView>(R.id.app_icon).setImageDrawable(info.loadIcon(packageManager))

            // Logika Pewarnaan berdasarkan ApplicationInfo API
            val colorView = view.findViewById<View>(R.id.color_indicator)
            val labelView = view.findViewById<TextView>(R.id.app_label)
            val flags = info.flags
            val sourceDir = info.sourceDir ?: ""
            val isSystemFlag = (flags and ApplicationInfo.FLAG_SYSTEM) != 0
            val isUpdatedSystemFlag = (flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            
            when {
                // Merah: Priv-App (pakai HPackages.isPrivilegedApp - akurat!)
                com.aistra.hail.utils.HPackages.isPrivilegedApp(info.packageName) -> colorView.setBackgroundColor(0xFFFF0000.toInt())

                // Kuning: System App yang di-update (bukan Priv-App)
                isUpdatedSystemFlag -> colorView.setBackgroundColor(0xFFFFD700.toInt())

                // Hijau: Sisanya (System biasa & User App)
                else -> colorView.setBackgroundColor(0xFF00FF00.toInt())
            }
            
            // Label lokasi folder
            labelView.text = when {
                sourceDir.contains("/system/priv-app/") -> "[system/priv-app]"
                sourceDir.contains("/system_ext/priv-app/") -> "[system_ext/priv-app]"
                sourceDir.contains("/product/priv-app/") -> "[product/priv-app]"
                sourceDir.contains("/vendor/priv-app/") -> "[vendor/priv-app]"
                sourceDir.contains("/system/app/") -> "[system/app]"
                sourceDir.contains("/system_ext/app/") -> "[system_ext/app]"
                sourceDir.contains("/product/app/") -> "[product/app]"
                sourceDir.contains("/vendor/app/") -> "[vendor/app]"
                sourceDir.contains("/data/app/") -> "[data/app]"
                else -> "[lainnya]"
            }
            val cb = view.findViewById<CheckBox>(R.id.app_checkbox)
            cb.setOnCheckedChangeListener(null)
            cb.isChecked = info.packageName in checkedPkgs
            cb.setOnCheckedChangeListener { _, isChecked ->
                if (isChecked) checkedPkgs.add(info.packageName) else checkedPkgs.remove(info.packageName)
            }
            return view
        }
    }
}
