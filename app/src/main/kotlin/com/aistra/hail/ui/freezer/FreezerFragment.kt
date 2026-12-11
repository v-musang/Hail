package com.aistra.hail.ui.freezer

import android.content.Intent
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

        grid.setOnItemLongClickListener { _, _, pos, _ ->
            val pkg = adapter.getPackageNameAt(pos) ?: return@setOnItemLongClickListener true
            val info = adapter.items[pos]
            val isFrozen = AppManager.isAppFrozen(pkg)
            com.google.android.material.dialog.MaterialAlertDialogBuilder(requireContext())
                .setTitle(info.name)
                .setItems(arrayOf(
                    if (isFrozen) "Lepaskan (Unfreeze)" else "Bekukan (Freeze)",
                    "Hapus dari daftar"
                )) { _, which ->
                    when (which) {
                        0 -> CoroutineScope(Dispatchers.IO).launch {
                            AppManager.setAppFrozen(pkg, !isFrozen)
                            activity?.runOnUiThread { reload() }
                        }
                        1 -> {
                            HailData.removeCheckedApp(pkg)
                            reload()
                        }
                    }
                }.show()
            true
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
            val flags = it.applicationInfo!!.flags
            val isSys = (flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM) != 0 ||
                        (flags and android.content.pm.ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            if (isSystem) isSys else !isSys
        }
        adapter.items = filtered
        adapter.notifyDataSetChanged()
    }

    private inner class FreezerAdapter : BaseAdapter() {
        var items: List<AppInfo> = emptyList()

        override fun getCount() = items.size + 1

        override fun getItem(position: Int): Any = if (position < items.size) items[position] else "ADD_BUTTON"

        override fun getItemId(position: Int) = position.toLong()

        fun getPackageNameAt(position: Int): String? {
            return if (position < items.size) items[position].packageName else null
        }

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            val icon = v.findViewById<ImageView>(R.id.freezer_icon)
            val name = v.findViewById<TextView>(R.id.freezer_name)
            val badge = v.findViewById<TextView>(R.id.freezer_badge)
            val colorBar = v.findViewById<View>(R.id.color_indicator)

            // Slot untuk tombol Tambah (+)
            if (position == items.size) {
                icon.setImageResource(android.R.drawable.ic_input_add)
                name.text = "Tambah"
                badge.visibility = View.GONE
                colorBar.setBackgroundColor(0x00000000)
                v.alpha = 1f
                v.setOnClickListener {
                    startActivity(Intent(requireContext(), AddAppActivity::class.java).putExtra("isSystem", isSystem))
                }
                return v
            }

            v.setOnClickListener(null)
            val info = items[position]
            info.applicationInfo?.let { icon.setImageDrawable(it.loadIcon(requireContext().packageManager)) }
            name.text = info.name
            val frozen = AppManager.isAppFrozen(info.packageName)
            badge.visibility = if (frozen) View.VISIBLE else View.GONE
            v.alpha = if (frozen) 0.6f else 1f

            // Logika Warna pakai API resmi Android
            val appInfo = info.applicationInfo
            val flags = appInfo?.flags ?: 0
            val sourceDir = appInfo?.sourceDir ?: ""
            val isSystemFlag = (flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM) != 0
            val isUpdatedSystemFlag = (flags and android.content.pm.ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0

            when {
                // Merah: Priv-App (System + di folder priv-app)
                // ATAU System + Updated System (misal Poco Launcher yang di-update lewat GetApps)
                (isSystemFlag && sourceDir.contains("/priv-app/")) ||
                (isSystemFlag && isUpdatedSystemFlag) -> colorBar.setBackgroundColor(0xFFFF0000.toInt())
                
                // Kuning: System App
                isSystemFlag || isUpdatedSystemFlag -> colorBar.setBackgroundColor(0xFFFFD700.toInt())
                
                // Hijau: User App
                else -> colorBar.setBackgroundColor(0xFF00FF00.toInt())
            }
            return v
        }
    }
}
