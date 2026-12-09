package com.aistra.hail.widgets

import android.content.Context
import android.content.Intent
import android.widget.RemoteViews
import android.widget.RemoteViewsService
import com.aistra.hail.R
import com.aistra.hail.app.AppInfo
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.AppIconCache
import com.aistra.hail.utils.HPackages

class WidgetFactory(private val context: Context) : RemoteViewsService.RemoteViewsFactory {

    private var items: List<AppInfo> = emptyList()

    override fun onCreate() {}

    override fun onDataSetChanged() {
        items = HailData.checkedList.filter { it.applicationInfo != null }
    }

    override fun onDestroy() { items = emptyList() }

    override fun getCount(): Int = items.size

    override fun getViewAt(position: Int): RemoteViews {
        val views = RemoteViews(context.packageName, R.layout.widget_freezer_item)
        val info = items[position]
        val pkg = info.packageName
        val appInfo = info.applicationInfo ?: return views

        views.setImageViewBitmap(
            R.id.item_icon,
            AppIconCache.getIconBitmap(context, appInfo, HPackages.myUserId)
        )
        views.setTextViewText(R.id.item_name, info.name)

        val fillIn = Intent().apply {
            putExtra(WidgetProvider.EXTRA_PACKAGE, pkg)
        }
        views.setOnClickFillInIntent(R.id.item_icon, fillIn)
        views.setOnClickFillInIntent(R.id.item_name, fillIn)
        return views
    }

    override fun getLoadingView(): RemoteViews? = null
    override fun getViewTypeCount(): Int = 1
    override fun getItemId(position: Int): Long = position.toLong()
    override fun hasStableIds(): Boolean = false
}
