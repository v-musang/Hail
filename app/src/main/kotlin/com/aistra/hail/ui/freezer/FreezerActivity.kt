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
        
        // Animasi masuk (Mengecil/Membesar)
        overridePendingTransition(R.anim.scale_in, 0)

        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        
        // PAKSA BACK LANGSUNG KE HOME SCREEN (Anti-Loop)
        toolbar.setNavigationOnClickListener { 
            val startMain = Intent(Intent.ACTION_MAIN)
            startMain.addCategory(Intent.CATEGORY_HOME)
            startMain.flags = Intent.FLAG_ACTIVITY_NEW_TASK
            startActivity(startMain)
            finish()
            overridePendingTransition(0, R.anim.scale_out)
        }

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
            val isFrozen = AppManager.isAppFrozen(info.packageName)
            
            MaterialAlertDialogBuilder(this)
                .setTitle(info.name)
                .setItems(arrayOf(
                    if (isFrozen) "Lepaskan (Unfreeze)" else "Bekukan (Freeze)",
                    "Hapus dari daftar"
                )) { _, which ->
                    when (which) {
                        0 -> {
                            CoroutineScope(Dispatchers.IO).launch {
                                AppManager.setAppFrozen(info.packageName, !isFrozen)
                                runOnUiThread { reload() }
                            }
                        }
                        1 -> {
                            HailData.removeCheckedApp(info.packageName)
                            reload()
                        }
                    }
                }.show()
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


    override fun onBackPressed() {
        val startMain = Intent(Intent.ACTION_MAIN)
        startMain.addCategory(Intent.CATEGORY_HOME)
        startMain.flags = Intent.FLAG_ACTIVITY_NEW_TASK
        startActivity(startMain)
        finish()
        overridePendingTransition(0, R.anim.scale_out)
    }

    private fun reload() {
        adapter.items = HailData.checkedList.filter { it.applicationInfo != null }
        adapter.notifyDataSetChanged()
        val total = adapter.items.size
        val frozen = adapter.items.count { AppManager.isAppFrozen(it.packageName) }
        subtitle.text = "Froze $frozen app(s) dari $total"
    }

    private inner class FreezerAdapter : BaseAdapter() {
        var items: List<AppInfo> = emptyList()
        override fun getCount() = items.size + 1 // +1 untuk tombol Tambah
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int) = position.toLong()
        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            
            // Jika posisi terakhir, tampilkan tombol "+"
            if (position == items.size) {
                val icon = v.findViewById<ImageView>(R.id.freezer_icon)
                val name = v.findViewById<TextView>(R.id.freezer_name)
                val badge = v.findViewById<TextView>(R.id.freezer_badge)
                
                // Pakai ikon tambah bawaan Android
                icon.setImageResource(android.R.drawable.ic_input_add)
                name.text = "Tambah"
                badge.visibility = View.GONE
                v.alpha = 1f
                
                // Klik tombol "+" untuk buka AddAppActivity
                v.setOnClickListener { 
                    startActivity(Intent(this@FreezerActivity, AddAppActivity::class.java))
                }
                return v
            }

            // Logika normal untuk aplikasi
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
