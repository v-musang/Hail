package com.aistra.hail.widgets

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.view.View
import android.widget.RemoteViews
import com.aistra.hail.R
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HPackages
import com.aistra.hail.utils.HUI
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class WidgetProvider : AppWidgetProvider() {

    companion object {
        const val ACTION_FREEZE_APP = "com.aistra.hail.widgets.FREEZE_APP"
        const val EXTRA_PACKAGE = "package"
        const val MAX_APPS = 8
    }

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        appWidgetIds.forEach { appWidgetId ->
            updateWidget(context, appWidgetManager, appWidgetId)
        }
    }

    override fun onReceive(context: Context, intent: Intent) {
        super.onReceive(context, intent)
        if (intent.action == ACTION_FREEZE_APP) {
            val pkg = intent.getStringExtra(EXTRA_PACKAGE) ?: return
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(pkg)
                val success = AppManager.setAppFrozen(pkg, !frozen)
                if (success) {
                    HUI.showToast(
                        if (!frozen) R.string.msg_freeze else R.string.msg_unfreeze,
                        HPackages.getApplicationInfoOrNull(pkg)?.loadLabel(context.packageManager) ?: pkg
                    )
                }
            }
            // Refresh widget setelah aksi
            val mgr = AppWidgetManager.getInstance(context)
            val ids = mgr.getAppWidgetIds(ComponentName(context, WidgetProvider::class.java))
            ids.forEach { updateWidget(context, mgr, it) }
        }
    }

    private fun updateWidget(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetId: Int
    ) {
        val views = RemoteViews(context.packageName, R.layout.widget_freezer)

        // Ambil aplikasi yang di-pin di Home Hail (maks 8)
        val pinned = HailData.checkedList
            .filter { it.pinned && it.applicationInfo != null }
            .take(MAX_APPS)

        val total = HailData.checkedList.count { it.pinned }
        views.setTextViewText(R.id.widget_title, "Freezer")
        views.setTextViewText(
            R.id.widget_subtitle,
            "$total app(s) • tap to freeze/unfreeze"
        )

        // Siapkan GridView via Adapter — pakai RemoteViewsService lebih ideal,
        // tapi untuk simplicity pakai ikon statis di layout dinamis.
        // Karena RemoteViews tidak mendukung GridView adapter langsung tanpa Service,
        // kita pakai pendekatan alternatif: tombol per app di layout.
        // (Untuk versi ringkas, kita set visibility grid dan pakai pendekatan lain.)

        // Fallback: jika pinned kosong, tampilkan pesan
        if (pinned.isEmpty()) {
            views.setTextViewText(R.id.widget_subtitle, "Pin apps in Hail first")
        }

        appWidgetManager.updateAppWidget(appWidgetId, views)
    }
}
