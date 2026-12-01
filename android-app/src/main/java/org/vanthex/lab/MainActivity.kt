package org.vanthex.lab

import android.Manifest
import android.app.Activity
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothManager
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanResult
import android.content.pm.PackageManager
import android.content.Intent
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.Bundle
import android.graphics.Color
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** Visible Android companion. Commands only change synthetic in-app lab objects. */
class MainActivity : Activity() {
    private enum class NodeState { CLEAN, ALERT, ISOLATED }
    private data class LabNode(val id: String, var state: NodeState = NodeState.CLEAN)

    private val nodes = mutableListOf(
        LabNode("LAB-01"), LabNode("LAB-02"), LabNode("LAB-03"), LabNode("LAB-04")
    )
    private val events = mutableListOf<String>()
    private var running = false
    private var simulatedLockOverlay = false
    private lateinit var statusView: TextView
    private lateinit var nodesView: TextView
    private lateinit var logView: TextView
    private lateinit var bleView: TextView
    private var bleScanning = false
    private var bleCallback: ScanCallback? = null
    private val bleHandler = Handler(Looper.getMainLooper())
    private val bleDevices = linkedMapOf<String, String>()
    private lateinit var lockPanel: LinearLayout
    private lateinit var startButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(12, 16, 24)
        window.navigationBarColor = Color.rgb(12, 16, 24)
        render()
        record("Lab companion opened")
    }

    private fun render() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 28, 24, 20)
            setBackgroundColor(Color.rgb(12, 16, 24))
        }
        val scroll = ScrollView(this)
        val content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }

        content.addView(label("VANTHEX-LAB", 28, Color.WHITE, true))
        content.addView(label("ANDROID RESEARCH CONSOLE  /  BUILD 0.2", 11, Color.rgb(93, 190, 220), true))
        content.addView(space(16))
        content.addView(label("SESSION OVERVIEW", 13, Color.LTGRAY, true))
        statusView = label("", 16, Color.WHITE, false)
        content.addView(statusView)
        startButton = actionButton("") { running = !running; updateUi(); record(if (running) "Lab session started" else "Lab session stopped") }
        content.addView(startButton)
        content.addView(actionButton("RUN SYNTHETIC PROPAGATION STEP") { runPropagationStep() })
        content.addView(space(18))
        content.addView(label("LAN / ADB EXPOSURE AUDIT", 13, Color.LTGRAY, true))
        content.addView(label("Read-only check of a user-selected private subnet. No pairing, authentication, or command execution.", 11, Color.rgb(145, 165, 185), false))
        content.addView(actionButton("OPEN LAN AUDIT") { startActivity(Intent(this, LanAuditActivity::class.java)) })
        content.addView(space(18))
        content.addView(label("BLUETOOTH / BLE DISCOVERY", 13, Color.LTGRAY, true))
        content.addView(label("Opt-in 10-second scan of public BLE advertisements only. No pairing, connection, writes, or device control.", 11, Color.rgb(145, 165, 185), false))
        content.addView(actionButton("SCAN NEARBY BLE DEVICES (10 SEC)") { requestBleScan() })
        content.addView(actionButton("STOP BLE SCAN") { stopBleScan() })
        bleView = label("No BLE scan yet.", 12, Color.rgb(190, 205, 220), false)
        content.addView(bleView)
        content.addView(actionButton("RAISE IN-APP LOCK-SCREEN SCENARIO") { showSimulatedLock() })
        content.addView(actionButton("DISMISS SCENARIO / RECOVER") { dismissSimulatedLock() })

        content.addView(space(18))
        content.addView(label("VIRTUAL NODE FLEET", 13, Color.LTGRAY, true))
        nodesView = label("", 14, Color.rgb(190, 205, 220), false)
        content.addView(nodesView)
        content.addView(actionButton("ISOLATE LAB-02") { setNodeState("LAB-02", NodeState.ISOLATED) })
        content.addView(actionButton("RELEASE LAB-02") { setNodeState("LAB-02", NodeState.CLEAN) })

        lockPanel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(16, 18, 16, 18)
            setBackgroundColor(Color.rgb(74, 20, 28))
            addView(label("SIMULATED LOCK SCREEN", 18, Color.WHITE, true))
            addView(label("This is an in-app training scenario only. Android remains fully accessible.", 13, Color.WHITE, false))
            addView(actionButton("EXIT SCENARIO") { dismissSimulatedLock() })
            visibility = View.GONE
        }
        content.addView(space(12))
        content.addView(lockPanel)

        content.addView(space(18))
        content.addView(label("AUDIT EVENT LOG", 13, Color.LTGRAY, true))
        logView = label("No events yet.", 12, Color.rgb(175, 190, 205), false)
        content.addView(logView)
        content.addView(space(12))
        content.addView(label("Scope: synthetic nodes, an in-app scenario overlay, and read-only BLE advertisement discovery. No device lock, boot persistence, self-propagation, external command execution, or access to other apps.", 10, Color.rgb(130, 148, 166), false))

        scroll.addView(content)
        root.addView(scroll)
        setContentView(root)
        updateUi()
    }

    private fun requestBleScan() {
        val permissions = if (Build.VERSION.SDK_INT >= 31) arrayOf(Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT) else arrayOf(Manifest.permission.ACCESS_FINE_LOCATION)
        if (permissions.any { checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED }) {
            requestPermissions(permissions, 4102)
            return
        }
        startBleScan()
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 4102) {
            if (grantResults.isNotEmpty() && grantResults.all { it == PackageManager.PERMISSION_GRANTED }) startBleScan()
            else record("BLE scan not started: required permission declined")
        }
    }

    private fun startBleScan() {
        if (bleScanning) return
        try {
            val manager = getSystemService(BLUETOOTH_SERVICE) as BluetoothManager
            val adapter = manager.adapter
            if (adapter == null || !adapter.isEnabled) {
                record("BLE unavailable: adapter missing or Bluetooth switched off")
                return
            }
            val scanner = adapter.bluetoothLeScanner ?: run {
                record("BLE scanner unavailable")
                return
            }
            bleDevices.clear()
            bleCallback = object : ScanCallback() {
                override fun onScanResult(callbackType: Int, result: ScanResult) {
                    val record = result.scanRecord
                    val name = record?.deviceName ?: "Unnamed BLE device"
                    val uuids = record?.serviceUuids?.joinToString(", ") { it.uuid.toString() } ?: "no advertised service UUID"
                    val key = "$name|$uuids"
                    bleDevices[key] = "$name | RSSI ${result.rssi} dBm | $uuids"
                    runOnUiThread { bleView.text = bleDevices.values.joinToString("\n").ifBlank { "Scanning…" } }
                }
                override fun onScanFailed(errorCode: Int) {
                    runOnUiThread { record("BLE scan failed: platform error $errorCode") }
                }
            }
            scanner.startScan(bleCallback)
            bleScanning = true
            bleView.text = "Scanning for 10 seconds…"
            record("BLE discovery started; public advertisements only")
            bleHandler.postDelayed({ stopBleScan() }, 10_000L)
        } catch (_: SecurityException) {
            record("BLE scan blocked by Android permission policy")
        } catch (e: Exception) {
            record("BLE scan could not start: ${e.javaClass.simpleName}")
        }
        updateUi()
    }

    private fun stopBleScan() {
        val callback = bleCallback ?: return
        try {
            val manager = getSystemService(BLUETOOTH_SERVICE) as BluetoothManager
            manager.adapter?.bluetoothLeScanner?.stopScan(callback)
        } catch (_: Exception) { }
        bleCallback = null
        bleScanning = false
        bleHandler.removeCallbacksAndMessages(null)
        if (::bleView.isInitialized) {
            bleView.text = if (bleDevices.isEmpty()) "Scan stopped. No BLE advertisements observed."
            else "Scan complete — ${bleDevices.size} device(s):\n" + bleDevices.values.joinToString("\n")
        }
        record("BLE discovery stopped")
        updateUi()
    }

    override fun onDestroy() {
        stopBleScan()
        super.onDestroy()
    }

    private fun runPropagationStep() {
        if (!running) {
            record("Propagation step rejected: start the lab session first")
            return
        }
        val source = nodes.firstOrNull { it.state == NodeState.ALERT }
        val target = nodes.firstOrNull { it.state == NodeState.CLEAN }
        if (source == null && target != null) {
            target.state = NodeState.ALERT
            record("Synthetic event: ${target.id} marked ALERT (seed event)")
        } else if (source != null && target != null) {
            target.state = NodeState.ALERT
            record("Synthetic edge: ${source.id} -> ${target.id}")
        } else {
            record("Propagation step complete: no eligible virtual targets")
        }
        updateUi()
    }

    private fun setNodeState(id: String, state: NodeState) {
        val node = nodes.firstOrNull { it.id == id } ?: return
        node.state = state
        record("${node.id} state changed to $state")
        updateUi()
    }

    private fun showSimulatedLock() {
        simulatedLockOverlay = true
        lockPanel.visibility = View.VISIBLE
        record("In-app lock-screen scenario displayed; Android system lock unchanged")
    }

    private fun dismissSimulatedLock() {
        simulatedLockOverlay = false
        if (::lockPanel.isInitialized) lockPanel.visibility = View.GONE
        record("In-app scenario dismissed; lab controls restored")
    }

    private fun updateUi() {
        if (!::statusView.isInitialized) return
        statusView.text = "SESSION: ${if (running) "ACTIVE" else "IDLE"}\nVIRTUAL NODES: ${nodes.size}\nALERT: ${nodes.count { it.state == NodeState.ALERT }}   ISOLATED: ${nodes.count { it.state == NodeState.ISOLATED }}\nREMOTE CHANNEL: DISCONNECTED"
        startButton.text = if (running) "STOP LAB SESSION" else "START LAB SESSION"
        nodesView.text = nodes.joinToString("\n") { "${it.id}    ${it.state}" }
        logView.text = if (events.isEmpty()) "No events yet." else events.takeLast(30).asReversed().joinToString("\n")
    }

    private fun record(message: String) {
        val time = SimpleDateFormat("HH:mm:ss", Locale.getDefault()).format(Date())
        events.add("[$time] $message")
        if (::logView.isInitialized) updateUi()
    }

    private fun actionButton(caption: String, action: () -> Unit) =
        Button(this).apply { text = caption; isAllCaps = false; setOnClickListener { action() } }

    private fun label(value: String, size: Int, color: Int, bold: Boolean) =
        TextView(this).apply {
            text = value
            textSize = size.toFloat()
            setTextColor(color)
            if (bold) setTypeface(typeface, android.graphics.Typeface.BOLD)
            setPadding(0, 7, 0, 7)
        }

    private fun space(heightPx: Int) = TextView(this).apply { height = heightPx }
}
