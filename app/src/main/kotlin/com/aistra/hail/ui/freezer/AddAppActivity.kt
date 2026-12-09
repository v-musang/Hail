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
