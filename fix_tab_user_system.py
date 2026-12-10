import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. UPDATE LAYOUT: Tambahkan TabLayout dan ViewPager
LAYOUT_MAIN = '''<?xml version="1.0" encoding="utf-8"?>
<androidx.coordinatorlayout.widget.CoordinatorLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/bg_freezer">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:orientation="vertical"
        android:paddingTop="32dp">

        <com.google.android.material.appbar.MaterialToolbar
            android:id="@+id/toolbar"
            android:layout_width="match_parent"
            android:layout_height="?attr/actionBarSize"
            android:layout_marginHorizontal="16dp"
            android:background="@android:color/transparent"
            app:navigationIcon="@drawable/ic_back_white"
            app:title="Freezer"
            app:titleTextColor="#FFFFFF"
            app:menu="@menu/menu_freezer" />

        <com.google.android.material.tabs.TabLayout
            android:id="@+id/tab_layout"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="@android:color/transparent"
            app:tabTextColor="#80FFFFFF"
            app:tabSelectedTextColor="#FFFFFF"
            app:tabIndicatorColor="#FFFFFF" />

        <androidx.viewpager2.widget.ViewPager2
            android:id="@+id/view_pager"
            android:layout_width="match_parent"
            android:layout_height="0dp"
            android:layout_weight="1" />

    </LinearLayout>

    <com.google.android.material.floatingactionbutton.FloatingActionButton
        android:id="@+id/fab_freeze_all"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_gravity="bottom|end"
        android:layout_marginBottom="32dp"
        android:layout_marginEnd="24dp"
        android:src="@drawable/ic_round_frozen"
        app:backgroundTint="#FFFFFF"
        app:tint="#1E3A5F" />

</androidx.coordinatorlayout.widget.CoordinatorLayout>
'''
write(f"{RES}/layout/activity_freezer.xml", LAYOUT_MAIN)

# 2. BUAT FRAGMENT BARU UNTUK MENAMPUNG GRID
FRAGMENT = '''package com.aistra.hail.ui.freezer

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
'''
write(f"{BASE}/ui/freezer/FreezerFragment.kt", FRAGMENT)

# 3. BUAT LAYOUT FRAGMENT
LAYOUT_FRAG = '''<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:paddingHorizontal="16dp">

    <GridView
        android:id="@+id/grid"
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:numColumns="4"
        android:horizontalSpacing="12dp"
        android:verticalSpacing="16dp"
        android:clipToPadding="false"
        android:stretchMode="columnWidth" />
</FrameLayout>
'''
write(f"{RES}/layout/fragment_freezer_grid.xml", LAYOUT_FRAG)

print("\n🎉 Selesai! Push ke GitHub.")
