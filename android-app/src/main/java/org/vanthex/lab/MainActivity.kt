package org.vanthex.lab

import android.app.Activity
import android.os.Bundle
import android.graphics.Color
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** Visible, local-only Android companion. All controls affect synthetic lab state. */
class MainActivity : Activity() {
    private lateinit var stateView: TextView
    private lateinit var logView: TextView
    private var running = false
    private val virtualNodes = 4

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(12, 16, 24)
        window.navigationBarColor = Color.rgb(12, 16, 24)
        render()
        log("Lab companion opened")
    }

    private fun render() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(28, 36, 28, 24)
            setBackgroundColor(Color.rgb(12, 16, 24))
        }
        val scroll = ScrollView(this)
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, 0, 0, 24)
        }

        content.addView(label("VANTHEX-LAB", 28, Color.WHITE, true))
        content.addView(label("ANDROID COMPANION  •  LOCAL LAB MODE", 12, Color.rgb(93, 190, 220), true))
        content.addView(space(22))
        content.addView(label("EXPERIMENT STATUS", 13, Color.LTGRAY, true))
        stateView = label(statusText(), 18, Color.WHITE, false)
        content.addView(stateView)
        content.addView(space(18))

        content.addView(actionButton(if (running) "STOP LAB SESSION" else "START LAB SESSION") {
            running = !running
            refreshState()
            log(if (running) "Session started" else "Session stopped")
        })
        content.addView(actionButton("RUN SYNTHETIC SCAN") {
            log("Synthetic scan complete: $virtualNodes virtual nodes checked; no device scan performed")
        })
        content.addView(actionButton("ISOLATE VIRTUAL NODE") {
            log("Isolation event recorded for virtual node LAB-02")
        })
        content.addView(actionButton("RELEASE VIRTUAL NODE") {
            log("Virtual node LAB-02 released")
        })
        content.addView(space(22))
        content.addView(label("EVENT LOG", 13, Color.LTGRAY, true))
        logView = label("Waiting for events…", 13, Color.rgb(185, 198, 212), false)
        content.addView(logView)
        content.addView(space(16))
        content.addView(label("Safety: controls affect this app's synthetic lab state only. Device lock, persistence, propagation, and external command execution are not implemented.", 11, Color.rgb(135, 150, 166), false))

        scroll.addView(content)
        root.addView(scroll)
        setContentView(root)
    }

    private fun statusText(): String =
        "SESSION: " + (if (running) "ACTIVE" else "IDLE") +
        "\nVIRTUAL NODES: " + virtualNodes +
        "\nCONTROL CHANNEL: NOT CONNECTED"

    private fun refreshState() { stateView.text = statusText() }

    private fun actionButton(caption: String, action: () -> Unit) =
        Button(this).apply {
            text = caption
            isAllCaps = false
            setOnClickListener { action() }
        }

    private fun label(value: String, size: Int, color: Int, bold: Boolean) =
        TextView(this).apply {
            text = value
            textSize = size.toFloat()
            setTextColor(color)
            if (bold) setTypeface(typeface, android.graphics.Typeface.BOLD)
            setPadding(0, 8, 0, 8)
        }

    private fun space(heightPx: Int) = TextView(this).apply { this.height = heightPx }

    private fun log(message: String) {
        val stamp = SimpleDateFormat("HH:mm:ss", Locale.getDefault()).format(Date())
        if (::logView.isInitialized) {
            logView.text = "[$stamp] $message\n" + logView.text.toString()
        }
    }
}
