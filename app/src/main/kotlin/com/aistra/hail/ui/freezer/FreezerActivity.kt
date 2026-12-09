package com.aistra.hail.ui.freezer

import android.os.Bundle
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
        setSupportActionBar(findViewById<MaterialToolbar>(R.id.toolbar))
        supportActionBar?.title = "Freezer"
        supportActionBar?.setDisplayHomeAsUpEnabled(true)

        subtitle = findViewById(R.id.freezer_subtitle)
        grid = findViewById(R.id.freezer_grid)
        grid.adapter = adapter

        grid.setOnItemClickListener { _, _, pos, _ ->
            val info = adapter.items[pos]
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(info.packageName)
                AppManager.setAppFrozen(info.packageName, !frozen)
                runOnUiThread {
                    HUI.showToast(
                        if (!frozen) R.string.msg_freeze else R.string.msg_unfreeze,
                        info.name
                    )
                    reload()
                }
            }
        }

        reload()
    }

    override fun onSupportNavigateUp(): Boolean {
        onBackPressedDispatcher.onBackPressed(); return true
    }

    private fun reload() {
        adapter.items = HailData.checkedList.filter { it.applicationInfo != null }
        adapter.notifyDataSetChanged()
        val total = adapter.items.size
        val frozen = adapter.items.count { AppManager.isAppFrozen(it.packageName) }
        subtitle.text = "$frozen / $total app(s) frozen"
    }

    private inner class FreezerAdapter : BaseAdapter() {
        var items: List<AppInfo> = emptyList()

        override fun getCount(): Int = items.size
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int): Long = position.toLong()

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            val info = items[position]
            val icon = v.findViewById<ImageView>(R.id.freezer_icon)
            val name = v.findViewById<TextView>(R.id.freezer_name)
            val badge = v.findViewById<TextView>(R.id.freezer_badge)

            info.applicationInfo?.let {
                icon.setImageDrawable(it.loadIcon(packageManager))
            } ?: icon.setImageDrawable(packageManager.defaultActivityIcon)
            name.text = info.name

            val frozen = AppManager.isAppFrozen(info.packageName)
            badge.visibility = if (frozen) View.VISIBLE else View.GONE
            v.alpha = if (frozen) 0.6f else 1f
            return v
        }
    }
}
