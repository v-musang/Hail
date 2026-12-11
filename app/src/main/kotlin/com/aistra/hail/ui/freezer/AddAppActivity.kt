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
    private var isSystemMode = false
    private var allApps: List<ApplicationInfo> = emptyList()
    private var filteredApps: List<ApplicationInfo> = emptyList()
    private lateinit var adapter: AppAdapter
    private lateinit var searchView: EditText
    private lateinit var checkBoxSystem: CheckBox
    private lateinit var listView: ListView

    override fun onCreate(savedInstanceState: Bundle?) {
        isSystemMode = intent.getBooleanExtra("isSystem", false)
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_add_app)
        
        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        supportActionBar?.title = "Pilih Aplikasi"
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        toolbar.setNavigationOnClickListener { finish() }

        searchView = findViewById(R.id.search_app)
        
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

        

        // PERBAIKAN LOGIKA SIMPAN: Hapus yang tidak dicentang, Tambah yang dicentang
        findViewById<Button>(R.id.btn_save).setOnClickListener {
            val checkedPkgs = adapter.getCheckedApps()
            CoroutineScope(Dispatchers.IO).launch {
                // HANYA TAMBAH yang dicentang, JANGAN hapus yang sudah ada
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
            val matchesSystem = if (isSystemMode) isSys else !isSys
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
            
            // Logika Pewarnaan
            val colorView = view.findViewById<View>(R.id.color_indicator)
            val flags = info.flags
            val isPriv = (flags and ApplicationInfo.FLAG_SYSTEM) != 0 && 
                         (info.sourceDir?.contains("/priv-app/") == true)
            val isSys = (flags and ApplicationInfo.FLAG_SYSTEM) != 0 || 
                        (flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            
            when {
                isPriv -> colorView.setBackgroundColor(0xFFFF0000.toInt()) // Merah (Priv)
                isSys -> colorView.setBackgroundColor(0xFFFFD700.toInt())  // Kuning (System)
                else -> colorView.setBackgroundColor(0xFF00FF00.toInt())   // Hijau (User)
            }
            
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
