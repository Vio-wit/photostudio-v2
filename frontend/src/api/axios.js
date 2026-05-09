import axios from "axios";

function getDefaultApiBaseUrl() {
  const protocol = window.location.protocol || "http:";
  const hostname = window.location.hostname || "127.0.0.1";
  return `${protocol}//${hostname}:8888`;
}

function formatErrorDetail(detail) {
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (typeof item === "string") {
          return item;
        }
        const path = Array.isArray(item?.loc) ? item.loc.join(".") : "";
        const msg = item?.msg || JSON.stringify(item);
        return path ? `${path}: ${msg}` : msg;
      })
      .join("; ");
  }

  if (detail && typeof detail === "object") {
    return detail.detail || detail.message || JSON.stringify(detail);
  }

  return detail;
}

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || getDefaultApiBaseUrl(),
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("photostudio_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    if (typeof crypto !== "undefined" && crypto.randomUUID) {
      config.headers["X-Request-ID"] = crypto.randomUUID();
    }
    return config;
  },
  (error) => Promise.reject(error)
);

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const requestId =
      error?.response?.headers?.["x-request-id"] ||
      error?.response?.data?.request_id ||
      "N/A";
    const detail = formatErrorDetail(error?.response?.data?.detail);
    const message = detail || error?.response?.data?.message || error?.message || "Request failed";

    const errorInfo = {
      url: error?.config?.url,
      method: error?.config?.method,
      status: error?.response?.status,
      requestId,
      message,
    };

    console.error("[API ERROR]", errorInfo);

    if (error?.response?.status === 401) {
      localStorage.removeItem("photostudio_token");
      localStorage.removeItem("photostudio_user");
    }

    error.userMessage = `${message} (request_id: ${requestId})`;
    error.apiErrorInfo = errorInfo;
    return Promise.reject(error);
  }
);

export default apiClient;
