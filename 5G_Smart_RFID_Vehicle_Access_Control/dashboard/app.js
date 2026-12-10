(() => {
  "use strict";

  const DEFAULT_WS_URL = "ws://10.101.0.97:8765";
  const GATE_OPEN_DURATION_MS = 3500;
  const MAX_VISIBLE_LOGS = 100;

  const wsUrlInput = document.getElementById("wsUrlInput");
  const toggleConnectBtn = document.getElementById("toggleConnectBtn");
  const connectionBadge = document.getElementById("connectionBadge");
  const connectionText = document.getElementById("connectionText");

  const totalScansValue = document.getElementById("totalScansValue");
  const grantedValue = document.getElementById("grantedValue");
  const deniedValue = document.getElementById("deniedValue");
  const successRateValue = document.getElementById("successRateValue");

  const gateVisualBox = document.getElementById("gateVisualBox");
  const gateStatusLabel = document.getElementById("gateStatusLabel");
  const gateLockIcon = document.getElementById("gateLockIcon");
  const latestCardInfo = document.getElementById("latestCardInfo");
  const lastEventMeta = document.getElementById("lastEventMeta");

  const logTableBody = document.getElementById("logTableBody");
  const clearLogsBtn = document.getElementById("clearLogsBtn");
  const exportCsvBtn = document.getElementById("exportCsvBtn");
  const simGrantedBtn = document.getElementById("simGrantedBtn");
  const simDeniedBtn = document.getElementById("simDeniedBtn");

  let socket = null;
  let gateCloseTimer = null;
  let state = {
    totalScans: 0,
    grantedCount: 0,
    deniedCount: 0,
    logs: []
  };

  function formatLocalTime(dateObj = new Date()) {
    return dateObj.toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: true
    }).toLowerCase();
  }

  function setConnectionStatus(status) {
    connectionBadge.classList.remove("status-connected", "status-disconnected", "status-connecting");

    if (status === "connected") {
      connectionBadge.classList.add("status-connected");
      connectionText.textContent = "Connected";
      toggleConnectBtn.textContent = "Disconnect";
      toggleConnectBtn.classList.remove("btn-connect");
      toggleConnectBtn.classList.add("btn-disconnect");
    } else if (status === "connecting") {
      connectionBadge.classList.add("status-connecting");
      connectionText.textContent = "Connecting...";
      toggleConnectBtn.textContent = "Cancel";
      toggleConnectBtn.classList.remove("btn-connect");
      toggleConnectBtn.classList.add("btn-disconnect");
    } else {
      connectionBadge.classList.add("status-disconnected");
      connectionText.textContent = "Disconnected";
      toggleConnectBtn.textContent = "Connect";
      toggleConnectBtn.classList.remove("btn-disconnect");
      toggleConnectBtn.classList.add("btn-connect");
    }
  }

  function updateKPIs() {
    const { totalScans, grantedCount, deniedCount } = state;
    const rate = totalScans > 0 ? Math.round((grantedCount / totalScans) * 100) : 0;

    totalScansValue.textContent = String(totalScans);
    grantedValue.textContent = String(grantedCount);
    deniedValue.textContent = String(deniedCount);
    successRateValue.textContent = `${rate}%`;
  }

  function setGateState(isOpen, uid = "", statusText = "") {
    if (gateCloseTimer) {
      clearTimeout(gateCloseTimer);
      gateCloseTimer = null;
    }

    if (isOpen) {
      gateVisualBox.classList.remove("is-closed");
      gateVisualBox.classList.add("is-open");
      gateStatusLabel.textContent = "OPEN";
      gateLockIcon.innerHTML =
        '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 9.9-1"></path>';

      gateCloseTimer = setTimeout(() => {
        setGateState(false);
      }, GATE_OPEN_DURATION_MS);
    } else {
      gateVisualBox.classList.remove("is-open");
      gateVisualBox.classList.add("is-closed");
      gateStatusLabel.textContent = "CLOSED";
      gateLockIcon.innerHTML =
        '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path>';
    }

    if (uid) {
      latestCardInfo.textContent = `Last UID: ${uid} (${statusText})`;
      lastEventMeta.textContent = statusText;
    }
  }

  function renderLogs() {
    logTableBody.innerHTML = "";

    if (state.logs.length === 0) {
      const emptyRow = document.createElement("tr");
      emptyRow.id = "emptyLogRow";
      const cell = document.createElement("td");
      cell.colSpan = 3;
      cell.className = "empty-state";
      cell.textContent = "No RFID scans recorded yet. Connect to WebSocket or use Test Mode.";
      emptyRow.appendChild(cell);
      logTableBody.appendChild(emptyRow);
      return;
    }

    for (const entry of state.logs) {
      const tr = document.createElement("tr");

      const tdTime = document.createElement("td");
      tdTime.className = "cell-time";
      tdTime.textContent = entry.time;

      const tdUid = document.createElement("td");
      tdUid.className = "cell-uid";
      tdUid.textContent = entry.uid;

      const tdStatus = document.createElement("td");
      const badge = document.createElement("span");
      const isGranted = entry.status.toUpperCase() === "GRANTED";
      badge.className = `badge ${isGranted ? "badge-granted" : "badge-denied"}`;
      badge.textContent = isGranted ? "GRANTED" : "DENIED";
      tdStatus.appendChild(badge);

      tr.appendChild(tdTime);
      tr.appendChild(tdUid);
      tr.appendChild(tdStatus);
      logTableBody.appendChild(tr);
    }
  }

  function recordScanEvent(eventData, updateGate = true) {
    const uid = String(eventData.uid || "unknown").trim();
    const status = String(eventData.status || "DENIED").toUpperCase() === "GRANTED" ? "GRANTED" : "DENIED";
    const time = eventData.time || formatLocalTime();

    if (typeof eventData.total_scans === "number") {
      state.totalScans = eventData.total_scans;
      state.grantedCount = Number(eventData.granted_count || 0);
      state.deniedCount = Number(eventData.denied_count || 0);
    } else {
      state.totalScans += 1;
      if (status === "GRANTED") {
        state.grantedCount += 1;
      } else {
        state.deniedCount += 1;
      }
    }

    state.logs.unshift({ time, uid, status, date: eventData.date || "" });
    if (state.logs.length > MAX_VISIBLE_LOGS) {
      state.logs.length = MAX_VISIBLE_LOGS;
    }

    updateKPIs();
    renderLogs();

    if (updateGate) {
      setGateState(status === "GRANTED", uid, status);
    }
  }

  function handleIncomingPayload(rawData) {
    let payload;
    try {
      payload = JSON.parse(rawData);
    } catch {
      return;
    }

    if (payload.type === "init" && Array.isArray(payload.logs)) {
      state.totalScans = Number(payload.total_scans || 0);
      state.grantedCount = Number(payload.granted_count || 0);
      state.deniedCount = Number(payload.denied_count || 0);
      state.logs = payload.logs.slice(0, MAX_VISIBLE_LOGS);
      updateKPIs();
      renderLogs();
      return;
    }

    if (payload.type === "clear") {
      clearDashboard();
      return;
    }

    if (payload.uid && payload.status) {
      recordScanEvent(payload, true);
    }
  }

  function connectWebSocket() {
    const url = wsUrlInput.value.trim() || DEFAULT_WS_URL;
    if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) {
      socket.close();
    }

    setConnectionStatus("connecting");
    try {
      socket = new WebSocket(url);
    } catch {
      setConnectionStatus("disconnected");
      return;
    }

    socket.addEventListener("open", () => {
      setConnectionStatus("connected");
    });

    socket.addEventListener("message", (event) => {
      handleIncomingPayload(event.data);
    });

    socket.addEventListener("close", () => {
      socket = null;
      setConnectionStatus("disconnected");
    });

    socket.addEventListener("error", () => {
      setConnectionStatus("disconnected");
    });
  }

  function disconnectWebSocket() {
    if (socket) {
      socket.close();
      socket = null;
    }
    setConnectionStatus("disconnected");
  }

  function clearDashboard() {
    state.totalScans = 0;
    state.grantedCount = 0;
    state.deniedCount = 0;
    state.logs = [];
    updateKPIs();
    renderLogs();
    setGateState(false);
    latestCardInfo.textContent = "Waiting for RFID scan...";
    lastEventMeta.textContent = "Idle";
  }

  function exportCsv() {
    if (state.logs.length === 0) {
      return;
    }
    const header = "Time,UID,Status\n";
    const rows = state.logs
      .map((row) => `"${row.time.replace(/"/g, '""')}","${row.uid.replace(/"/g, '""')}","${row.status}"`)
      .join("\n");

    const blob = new Blob([header + rows], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `rfid_access_logs_${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  // Event Listeners
  toggleConnectBtn.addEventListener("click", () => {
    if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) {
      disconnectWebSocket();
    } else {
      connectWebSocket();
    }
  });

  clearLogsBtn.addEventListener("click", () => {
    clearDashboard();
    if (socket && socket.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ action: "clear" }));
    }
  });

  exportCsvBtn.addEventListener("click", exportCsv);

  simGrantedBtn.addEventListener("click", () => {
    recordScanEvent({ uid: "f4 31 3 7", status: "GRANTED", time: formatLocalTime() });
  });

  simDeniedBtn.addEventListener("click", () => {
    recordScanEvent({ uid: "97 94 d5 6", status: "DENIED", time: formatLocalTime() });
  });

  // Initialize UI
  updateKPIs();
  renderLogs();
  setConnectionStatus("disconnected");
})();
