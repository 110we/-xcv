package org.vanthex.lab

import java.net.InetSocketAddress
import java.net.Socket

/**
 * Bounded, non-invasive ADB exposure check.
 * Checks only TCP reachability of port 5555; sends no protocol bytes or commands.
 */
object LanAdbAudit {
    data class Result(val host: String, val portOpen: Boolean, val detail: String)

    fun scanPrivate24(prefix: String, callback: (String) -> Unit, complete: (List<Result>) -> Unit) {
        require(isPrivatePrefix(prefix)) { "Enter a private IPv4 /24 prefix, e.g. 192.168.1" }
        Thread {
            val results = mutableListOf<Result>()
            for (hostId in 1..32) {
                val host = "$prefix.$hostId"
                val open = try {
                    Socket().use { socket ->
                        socket.connect(InetSocketAddress(host, 5555), 350)
                        true
                    }
                } catch (_: Exception) {
                    false
                }
                results += Result(host, open, if (open) "TCP 5555 reachable; ADB exposure needs manual verification" else "TCP 5555 not reachable")
                callback("$host — " + if (open) "PORT OPEN" else "no response")
                try { Thread.sleep(120) } catch (_: InterruptedException) { break }
            }
            complete(results)
        }.apply { isDaemon = true; name = "vanthex-lan-audit" }.start()
    }

    private fun isPrivatePrefix(value: String): Boolean {
        val parts = value.split(".")
        if (parts.size != 3 || parts.any { it.isEmpty() || it.toIntOrNull() == null }) return false
        val nums = parts.map { it.toInt() }
        if (nums.any { it !in 0..255 }) return false
        return nums[0] == 10 ||
            (nums[0] == 172 && nums[1] in 16..31) ||
            (nums[0] == 192 && nums[1] == 168)
    }
}
