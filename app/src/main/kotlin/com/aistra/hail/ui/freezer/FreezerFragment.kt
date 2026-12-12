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
import com.google.android.material.dialog.MaterialAlertDialogBuilder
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
        return view
    }

    override fun onResume() {
        super.onResume()
        reload()
    }

    
    fun refreshData() {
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

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            val icon = v.findViewById<ImageView>(R.id.freezer_icon)
            val name = v.findViewById<TextView>(R.id.freezer_name)
            val badge = v.findViewById<TextView>(R.id.freezer_badge)
            val colorBar = v.findViewById<View>(R.id.color_indicator)
            val labelView = v.findViewById<TextView>(R.id.freezer_label)

            // Slot tombol Tambah (+)
            if (position == items.size) {
                icon.setImageResource(android.R.drawable.ic_input_add)
                name.text = "Tambah"
                badge.visibility = View.GONE
                colorBar.setBackgroundColor(0x00000000)
                v.alpha = 1f
                v.setOnClickListener {
                    startActivity(Intent(requireContext(), AddAppActivity::class.java).putExtra("isSystem", isSystem))
                }
                v.setOnLongClickListener(null)
                return v
            }

            val info = items[position]
            info.applicationInfo?.let { icon.setImageDrawable(it.loadIcon(requireContext().packageManager)) }
            name.text = info.name
            val frozen = AppManager.isAppFrozen(info.packageName)
            badge.visibility = if (frozen) View.VISIBLE else View.GONE
            v.alpha = if (frozen) 0.6f else 1f

            // Warna berdasarkan folder path (akurat)
            val appInfo = info.applicationInfo
            val sourceDir = appInfo?.sourceDir ?: ""
            val flags = appInfo?.flags ?: 0
            val isUpdatedSystemFlag = (flags and android.content.pm.ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
            when {
                // Merah: Priv-App (pakai HPackages.isPrivilegedApp - akurat!)
                com.aistra.hail.utils.HPackages.isPrivilegedApp(info.packageName) -> colorBar.setBackgroundColor(0xFFFF0000.toInt())

                // Kuning: System App yang di-update (bukan Priv-App)
                isUpdatedSystemFlag -> colorBar.setBackgroundColor(0xFFFFD700.toInt())

                // Hijau: Sisanya (System biasa & User App)
                else -> colorBar.setBackgroundColor(0xFF00FF00.toInt())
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

            // KLIK: Buka aplikasi (atau unfreeze dulu)
            v.setOnClickListener {
                val pkg = info.packageName
                CoroutineScope(Dispatchers.IO).launch {
                    val frozenNow = AppManager.isAppFrozen(pkg)
                    if (frozenNow) AppManager.setAppFrozen(pkg, false)
                    activity?.runOnUiThread {
                        reload()
                        activity?.packageManager?.getLaunchIntentForPackage(pkg)?.let { startActivity(it) }
                    }
                }
            }

            // TEKAN LAMA: Pop-up menu Bekukan / Hapus
            v.setOnLongClickListener {
                val pkg = info.packageName
                val isFrozenNow = AppManager.isAppFrozen(pkg)
                MaterialAlertDialogBuilder(requireContext())
                    .setTitle(info.name)
                    .setItems(arrayOf(
                        if (isFrozenNow) "Lepaskan (Unfreeze)" else "Bekukan (Freeze)",
                        "Hapus dari daftar"
                    )) { _, which ->
                        when (which) {
                            0 -> CoroutineScope(Dispatchers.IO).launch {
                                AppManager.setAppFrozen(pkg, !isFrozenNow)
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
            return v
        }
    }
}
