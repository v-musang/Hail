package com.aistra.hail.ui.freezer

import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.CheckBox
import android.widget.ImageView
import android.widget.ListView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.aistra.hail.R
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HPackages
import com.google.android.material.appbar.MaterialToolbar
import android.content.pm.ApplicationInfo

class AddAppActivity : AppCompatActivity() {
    private val allApps: List<ApplicationInfo> by lazy { HPackages.getInstalledApplications() }
    private val selectedPkgs = mutableSetOf<String>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_add_app)
        
        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        supportActionBar?.title = "Pilih Aplikasi"
        supportActionBar?.setDisplayHomeAsUpEnabled(true)

        val list = findViewById<ListView>(R.id.app_list)
        list.adapter = object : BaseAdapter() {
            override fun getCount() = allApps.size
            override fun getItem(pos: Int) = allApps[pos]
            override fun getItemId(pos: Int) = pos.toLong()
            override fun getView(pos: Int, v: View?, p: ViewGroup?): View {
                val view = v ?: layoutInflater.inflate(R.layout.item_add_app, p, false)
                val info = allApps[pos]
                view.findViewById<TextView>(R.id.app_name).text = info.loadLabel(packageManager)
                view.findViewById<ImageView>(R.id.app_icon).setImageDrawable(info.loadIcon(packageManager))
                val cb = view.findViewById<CheckBox>(R.id.app_checkbox)
                cb.isChecked = HailData.isChecked(info.packageName)
                cb.setOnCheckedChangeListener { _, isChecked ->
                    if (isChecked) selectedPkgs.add(info.packageName) else selectedPkgs.remove(info.packageName)
                }
                return view
            }
        }

        findViewById<View>(R.id.btn_save).setOnClickListener {
            selectedPkgs.forEach {
                if (!HailData.isChecked(it)) HailData.addCheckedApp(it)
            }
            finish()
        }
    }
}
