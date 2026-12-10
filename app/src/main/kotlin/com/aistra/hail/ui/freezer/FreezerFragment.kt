package com.aistra.hail.ui.freezer

import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.GridView
import android.widget.ImageView
import android.widget.TextView
import androidx.fragment.app.Fragment
import com.aistra.hail.R
import com.aistra.hail.app.AppInfo
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HUI
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class FreezerFragment(private val isSystem: Boolean) : Fragment() {
    private lateinit var grid: GridView
    private val adapter = FreezerAdapter()

    override fun onCreateView(inflater: LayoutInflater, container: ViewGroup?, savedInstanceState: Bundle?): View {
        val view = inflater.inflate(R.layout.fragment_freezer_grid, container, false)
        grid = view.findViewById(R.id.grid)
        grid.adapter = adapter
        
        grid.setOnItemClickListener { _, _, pos, _ ->
            val pkg = adapter.getPackageNameAt(pos) ?: return@setOnItemClickListener
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(pkg)
                if (frozen) AppManager.setAppFrozen(pkg, false)
                activity?.runOnUiThread {
                    reload()
                    activity?.packageManager?.getLaunchIntentForPackage(pkg)?.let { startActivity(it) }
                }
            }
        }
        return view
    }

    override fun onResume() {
        super.onResume()
        reload()
    }

    private fun reload() {
        val all = HailData.checkedList.filter { it.applicationInfo != null }
        val filtered = all.filter {
            val isSys = (it.applicationInfo!!.flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM) != 0
            if (isSystem) isSys else !isSys
        }
        adapter.items = filtered
        adapter.notifyDataSetChanged()
    }

    private inner class FreezerAdapter : BaseAdapter() {
        var items: List<AppInfo> = emptyList()
        override fun getCount() = items.size
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int) = position.toLong()
        
        fun getPackageNameAt(position: Int): String? {
            return if (position < items.size) items[position].packageName else null
        }

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            val info = items[position]
            val icon = v.findViewById<ImageView>(R.id.freezer_icon)
            val name = v.findViewById<TextView>(R.id.freezer_name)
            val badge = v.findViewById<TextView>(R.id.freezer_badge)
            
            info.applicationInfo?.let { icon.setImageDrawable(it.loadIcon(requireContext().packageManager)) }
            name.text = info.name
            val frozen = AppManager.isAppFrozen(info.packageName)
            badge.visibility = if (frozen) View.VISIBLE else View.GONE
            v.alpha = if (frozen) 0.6f else 1f
            return v
        }
    }
}
