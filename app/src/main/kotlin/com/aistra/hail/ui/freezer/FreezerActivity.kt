package com.aistra.hail.ui.freezer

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
        // Tombol back langsung keluar (finish)
        toolbar.setNavigationOnClickListener { onBackPressedDispatcher.onBackPressed() }

        subtitle = findViewById(R.id.freezer_subtitle)
        grid = findViewById(R.id.freezer_grid)
        grid.adapter = adapter

        // KLIK BIASA: Buka Aplikasi / Unfreeze
        grid.setOnItemClickListener { _, _, pos, _ ->
            val info = adapter.items[pos]
            if (info.applicationInfo == null) {
                HUI.showToast(R.string.app_not_installed)
                return@setOnItemClickListener
            }
            
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(info.packageName)
                if (frozen) {
                    // Kalau beku, cairkan dulu
                    AppManager.setAppFrozen(info.packageName, false)
                }
                // Buka aplikasinya
                runOnUiThread {
                    if (frozen) HUI.showToast(R.string.msg_unfreeze, info.name)
                    reload()
                    packageManager.getLaunchIntentForPackage(info.packageName)?.let {
                        startActivity(it)
                    } ?: HUI.showToast(R.string.activity_not_found)
                }
            }
        }

        // TEKAN LAMA: Bekukan Aplikasi
        grid.setOnItemLongClickListener { _, _, pos, _ ->
            val info = adapter.items[pos]
            MaterialAlertDialogBuilder(this)
                .setTitle(info.name)
                .setMessage("Bekukan aplikasi ini?")
                .setPositiveButton("Bekukan") { _, _ ->
                    CoroutineScope(Dispatchers.IO).launch {
                        AppManager.setAppFrozen(info.packageName, true)
                        runOnUiThread {
                            HUI.showToast(R.string.msg_freeze, info.name)
                            reload()
                        }
                    }
                }
                .setNegativeButton("Batal", null)
                .show()
            true
        }

        reload()
    }

    override fun onCreateOptionsMenu(menu: Menu): Boolean {
        menuInflater.inflate(R.menu.menu_freezer, menu)
        return true
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        when (item.itemId) {
            R.id.action_add_app -> {
                startActivity(Intent(this, AddAppActivity::class.java))
                return true
            }
            R.id.action_freeze_all -> {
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
                        HUI.showToast("$count aplikasi berhasil dibekukan")
                        reload()
                    }
                }
                return true
            }
        }
        return super.onOptionsItemSelected(item)
    }

    override fun onResume() {
        super.onResume()
        reload() // Refresh list saat kembali dari AddAppActivity
    }

    private fun reload() {
        adapter.items = HailData.checkedList.filter { it.applicationInfo != null }
        adapter.notifyDataSetChanged()
        val total = adapter.items.size
        val frozen = adapter.items.count { AppManager.isAppFrozen(it.packageName) }
        subtitle.text = "Froze $frozen app(s) dari $total terpilih"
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
