package com.aistra.hail.ui.freezer

import android.content.Intent
import android.os.Bundle
import android.view.Menu
import android.view.MenuItem
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.fragment.app.Fragment
import androidx.viewpager2.adapter.FragmentStateAdapter
import com.aistra.hail.R
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HUI
import com.google.android.material.appbar.MaterialToolbar
import com.google.android.material.floatingactionbutton.FloatingActionButton
import com.google.android.material.tabs.TabLayoutMediator
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class FreezerActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_freezer)
        overridePendingTransition(R.anim.scale_in, 0)

        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() { goHome() }
        })
        toolbar.setNavigationOnClickListener { goHome() }

        val viewPager = findViewById<androidx.viewpager2.widget.ViewPager2>(R.id.view_pager)
        val tabLayout = findViewById<com.google.android.material.tabs.TabLayout>(R.id.tab_layout)

        viewPager.adapter = object : FragmentStateAdapter(this) {
            override fun getItemCount(): Int = 2
            override fun createFragment(position: Int): Fragment {
                return FreezerFragment(isSystem = position == 1)
            }
        }

        TabLayoutMediator(tabLayout, viewPager) { tab, position ->
            tab.text = if (position == 0) "User App" else "System App"
        }.attach()

        findViewById<FloatingActionButton>(R.id.fab_freeze_all).setOnClickListener {
            CoroutineScope(Dispatchers.IO).launch {
                val appsToFreeze = HailData.checkedList.filter { !AppManager.isAppFrozen(it.packageName) }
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
                    recreate()
                }
            }
        }
    }

    override fun onCreateOptionsMenu(menu: Menu): Boolean {
        menuInflater.inflate(R.menu.menu_freezer, menu)
        return true
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        if (item.itemId == R.id.action_settings) {
            showModeDialog()
            return true
        }
        if (item.itemId == R.id.action_diagnosa) {
            showDiagnosaDialog()
            return true
        }
        if (item.itemId == R.id.action_mode_kerja) {
            showModeDialog()
            return true
        }
        if (item.itemId == R.id.action_diagnosa) {
            showDiagnosaDialog()
            return true
        }
        if (item.itemId == R.id.action_add_app) {
            startActivity(Intent(this, AddAppActivity::class.java))
            return true
        }
        return super.onOptionsItemSelected(item)
    }

    
    private fun showModeDialog() {
        val modes = arrayOf("Freezer (No Root)", "Shizuku (Paksa Berhenti)", "Root (Paksa Berhenti)")
        val values = arrayOf("dhizuku_hide_suspend", "shizuku_stop", "su_stop")
        val currentMode = com.aistra.hail.app.HailData.workingMode
        val checkedItem = values.indexOf(currentMode).coerceAtLeast(0)
        
        com.google.android.material.dialog.MaterialAlertDialogBuilder(this)
            .setTitle("Pilih Mode Kerja")
            .setSingleChoiceItems(modes, checkedItem) { dialog, which ->
                com.aistra.hail.app.HailData.changeWorkingMode(values[which])
                HUI.showToast("Mode kerja diubah ke: ${modes[which]}")
                dialog.dismiss()
            }
            .setNegativeButton("Batal", null)
            .show()
    }

    
    
        com.google.android.material.dialog.MaterialAlertDialogBuilder(this)
            .setTitle("Diagnosa Path (15 Pertama)")
            .setMessage(sb.toString())
            .setPositiveButton("Tutup", null)
            .show()
    }

    
    private fun showModeDialog() {
        // Baca mode kerja dari HailData (sinkron dengan Pengaturan Hail)
        val currentMode = com.aistra.hail.app.HailData.workingMode
        val modeName = when (currentMode) {
            "dhizuku_hide_suspend" -> "Freezer (No Root)"
            "shizuku_stop" -> "Shizuku - Paksa Berhenti"
            "su_stop" -> "Root - Paksa Berhenti"
            else -> "Siaga"
        }
        // Tampilkan pop-up pilihan (sama seperti di Hail)
        val modes = arrayOf("Siaga", "Freezer (No Root)", "Shizuku - Paksa Berhenti", "Root - Paksa Berhenti")
        val values = arrayOf("default", "dhizuku_hide_suspend", "shizuku_stop", "su_stop")
        val checked = values.indexOf(currentMode).coerceAtLeast(0)
        
        com.google.android.material.dialog.MaterialAlertDialogBuilder(this)
            .setTitle("Pilih Mode Kerja (Saat ini: $modeName)")
            .setSingleChoiceItems(modes, checked) { dialog, which ->
                com.aistra.hail.app.HailData.changeWorkingMode(values[which])
                HUI.showToast("Mode diubah ke: ${modes[which]}")
                dialog.dismiss()
            }
            .setNegativeButton("Batal", null)
            .show()
    }

    private fun showDiagnosaDialog() {
        val apps = com.aistra.hail.app.HailData.checkedList.filter { it.applicationInfo != null }
        val sb = StringBuilder()
        apps.take(15).forEach {
            val info = it.applicationInfo!!
            val src = info.sourceDir ?: "unknown"
            sb.append("${it.name}\nPath: $src\n\n")
        }
        com.google.android.material.dialog.MaterialAlertDialogBuilder(this)
            .setTitle("Diagnosa Path (15 Pertama)")
            .setMessage(sb.toString())
            .setPositiveButton("Tutup", null)
            .show()
    }

    private fun goHome() {
        val intent = Intent(Intent.ACTION_MAIN).apply {
            addCategory(Intent.CATEGORY_HOME)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK
        }
        startActivity(intent)
        finish()
        overridePendingTransition(0, R.anim.scale_out)
    }
}
