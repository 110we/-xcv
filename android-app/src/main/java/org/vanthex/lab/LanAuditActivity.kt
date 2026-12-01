package org.vanthex.lab

import android.app.Activity
import android.os.Bundle
import android.graphics.Color
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** Read-only reachability check for TCP/5555 on a small, user-selected private /24 range. */
class LanAuditActivity : Activity() {
    private lateinit var output: TextView
    private lateinit var prefix: EditText
    private var running = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(24, 28, 24, 24); setBackgroundColor(Color.rgb(12,16,24)) }
        root.addView(TextView(this).apply { text = "LAN / ADB EXPOSURE AUDIT"; textSize = 22f; setTextColor(Color.WHITE) })
        root.addView(TextView(this).apply { text = "Enter a private IPv4 /24 prefix. The audit checks only hosts .1–.32 on TCP 5555. It sends no ADB data, does not pair, authenticate, or execute commands."; textSize = 13f; setTextColor(Color.LTGRAY) })
        prefix = EditText(this).apply { setSingleLine(true); setText("192.168.1"); setTextColor(Color.WHITE); hint = "192.168.1" }
        root.addView(prefix)
        root.addView(Button(this).apply { text = "START READ-ONLY AUDIT"; setOnClickListener { startAudit() } })
        root.addView(Button(this).apply { text = "BACK"; setOnClickListener { finish() } })
        output = TextView(this).apply { text = "No scan performed."; textSize = 13f; setTextColor(Color.rgb(190,205,220)) }
        val scroll = ScrollView(this); scroll.addView(output); root.addView(scroll, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        setContentView(root)
    }

    private fun startAudit() {
        if (running) return
        val subnet = prefix.text.toString().trim()
        val p = subnet.split(".")
        val n = p.mapNotNull { it.toIntOrNull() }
        val privateRange = n.size == 3 && p.size == 3 && n.all { it in 0..255 } &&
            (n[0] == 10 || (n[0] == 172 && n[1] in 16..31) || (n[0] == 192 && n[1] == 168))
        if (!privateRange) { output.text = "Invalid input. Use a private prefix such as 192.168.1"; return }
        running = true
        output.text = "Scanning $subnet.1–$subnet.32 on TCP 5555…\n"
        Thread {
            val found = mutableListOf<String>()
            for (i in 1..32) {
                val host = "$subnet.$i"
                val open = try { java.net.Socket().use { it.connect(java.net.InetSocketAddress(host, 5555), 350) }; true } catch (_: Exception) { false }
                if (open) found.add(host)
                runOnUiThread { output.append("$host — ${if (open) "TCP 5555 reachable" else "no response"}\n") }
                try { Thread.sleep(120) } catch (_: InterruptedException) { break }
            }
            runOnUiThread {
                running = false
                output.append("\nFinished. Reachable endpoints: ${found.size}. A reachable port is only an exposure indicator, not proof of ADB or a vulnerability.")
            }
        }.apply { isDaemon = true; name = "vanthex-lan-audit" }.start()
    }
}
