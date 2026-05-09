<template>
  <button class="log-btn" @click="openPanel">日志</button>

  <div v-if="visible" class="overlay" @click.self="visible = false">
    <div class="panel">
      <div class="panel-header">
        <h3>运行日志面板</h3>
        <div class="actions">
          <button @click="refreshLogs">刷新</button>
          <button @click="exportLogs">导出</button>
          <button @click="visible = false">关闭</button>
        </div>
      </div>

      <div class="hint">
        这里会同时显示前端本地日志、前端开发服务器日志、后端结构化日志和后端控制台日志。排查接口问题时，优先关注带
        <code>request_id</code> 的报错。
      </div>

      <section>
        <h4>前端本地日志</h4>
        <pre>{{ clientLogsText }}</pre>
      </section>

      <section>
        <h4>前端开发日志</h4>
        <pre>{{ frontendConsole }}</pre>
      </section>

      <section>
        <h4>后端结构化日志</h4>
        <pre>{{ backendStructured }}</pre>
      </section>

      <section>
        <h4>后端控制台日志</h4>
        <pre>{{ backendConsole }}</pre>
      </section>

      <div v-if="panelError" class="error">{{ panelError }}</div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from "vue";
import { debugApi } from "../api/debug";

const visible = ref(false);
const frontendConsole = ref("未加载");
const backendConsole = ref("未加载");
const backendStructured = ref("未加载");
const panelError = ref("");

const clientLogsText = computed(() => {
  const logs = window.__clientLogs || [];
  if (!logs.length) return "暂无前端本地日志";
  return logs.slice(-120).join("\n");
});

function downloadText(filename, text) {
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}

async function refreshLogs() {
  panelError.value = "";
  const token = localStorage.getItem("photostudio_token");

  if (!token) {
    frontendConsole.value = "请先登录后再查看服务端日志。";
    backendConsole.value = "请先登录后再查看服务端日志。";
    backendStructured.value = "请先登录后再查看服务端日志。";
    return;
  }

  try {
    const result = await debugApi.getLogs(120);
    if (result.success) {
      frontendConsole.value = result.data.frontend_console.join("\n");
      backendConsole.value = result.data.backend_console.join("\n");
      backendStructured.value = result.data.backend_structured.join("\n");
    } else {
      const message = result.detail || result.message || "加载失败";
      frontendConsole.value = message;
      backendConsole.value = message;
      backendStructured.value = message;
    }
  } catch (error) {
    const message =
      error.userMessage || error.response?.data?.detail || error.message || "加载日志失败";
    frontendConsole.value = message;
    backendConsole.value = message;
    backendStructured.value = message;
    panelError.value = message;
  }
}

function exportLogs() {
  const now = new Date().toISOString().replace(/[:.]/g, "-");
  const payload = [
    "# PhotoStudio 日志导出",
    `时间: ${new Date().toLocaleString()}`,
    "",
    "## 前端本地日志",
    clientLogsText.value,
    "",
    "## 前端开发日志",
    frontendConsole.value,
    "",
    "## 后端结构化日志",
    backendStructured.value,
    "",
    "## 后端控制台日志",
    backendConsole.value,
  ].join("\n");

  downloadText(`photostudio-logs-${now}.txt`, payload);
}

async function openPanel() {
  visible.value = true;
  await refreshLogs();
}
</script>

<style scoped>
.log-btn {
  position: fixed;
  right: 18px;
  bottom: 18px;
  z-index: 1500;
  border: 0;
  background: #1f5f8b;
  color: #fff;
  padding: 10px 14px;
  border-radius: 10px;
  cursor: pointer;
}

.overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 1600;
  display: grid;
  place-items: center;
}

.panel {
  width: min(1100px, 95vw);
  max-height: 88vh;
  overflow: auto;
  background: #fff;
  border-radius: 12px;
  padding: 16px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.actions button {
  border: 1px solid #d0d5dd;
  background: #f9fafb;
  padding: 6px 10px;
  border-radius: 8px;
  cursor: pointer;
}

.hint {
  margin: 10px 0 12px;
  color: #475467;
  font-size: 13px;
}

section {
  margin-bottom: 12px;
}

pre {
  white-space: pre-wrap;
  background: #101828;
  color: #f2f4f7;
  padding: 10px;
  border-radius: 8px;
  font-size: 12px;
}

.error {
  margin-top: 8px;
  color: #b42318;
  font-size: 13px;
}
</style>
