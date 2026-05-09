import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";

function addClientLog(message) {
  if (!window.__clientLogs) window.__clientLogs = [];
  const ts = new Date().toISOString();
  window.__clientLogs.push(`[${ts}] ${message}`);
  if (window.__clientLogs.length > 500) {
    window.__clientLogs = window.__clientLogs.slice(-500);
  }
}

function showFatalError(message) {
  const root = document.getElementById("app");
  if (!root) return;
  root.innerHTML = `
    <div style="padding:24px;font-family:'Segoe UI',sans-serif;">
      <h2 style="color:#b42318;margin:0 0 12px;">前端运行错误</h2>
      <pre style="white-space:pre-wrap;background:#fff4f4;border:1px solid #ffd0d0;padding:12px;border-radius:8px;">${message}</pre>
      <p style="color:#475467;">请点击右下角日志按钮，复制错误信息给开发者。</p>
    </div>
  `;
}

window.addEventListener("error", (event) => {
  const msg = event?.error?.stack || event?.message || "unknown error";
  addClientLog(`[FRONTEND ERROR] ${msg}`);
  console.error("[FRONTEND ERROR]", event.error || event.message);
});

window.addEventListener("unhandledrejection", (event) => {
  const msg = event?.reason?.stack || event?.reason || "unknown rejection";
  addClientLog(`[UNHANDLED PROMISE] ${msg}`);
  console.error("[UNHANDLED PROMISE]", event.reason);
});

addClientLog("app_boot_start");
const fallback = document.getElementById("fallback");
if (fallback) {
  fallback.remove();
  addClientLog("fallback_removed");
}

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);
app.use(router);
app.config.errorHandler = (err, instance, info) => {
  const msg = `${err?.message || err} ${info || ""}`;
  addClientLog(`[VUE ERROR] ${msg}`);
  console.error("[VUE ERROR]", { err, instance, info });
  showFatalError(msg);
};

app.mount("#app");
addClientLog("app_boot_complete");
