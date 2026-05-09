<template>
  <div class="bookings">
    <div class="toolbar">
      <select v-model="statusFilter">
        <option value="">全部状态</option>
        <option value="pending">待确认</option>
        <option value="approved">已确认</option>
        <option value="rejected">已拒绝</option>
        <option value="completed">已完成</option>
        <option value="cancelled">已取消</option>
      </select>
      <button class="btn-primary" @click="showCreateModal = true">+ 创建预约</button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="filteredBookings.length === 0" class="empty">
      <p>暂无预约记录</p>
    </div>

    <div v-else class="bookings-list">
      <div v-for="booking in filteredBookings" :key="booking.id" class="booking-item">
        <div class="booking-info">
          <div class="booking-title">{{ booking.package_name }}</div>
          <div class="booking-subtitle">
            {{ booking.customer_name }} · {{ booking.booking_time }} · {{ booking.duration }}分钟
          </div>
        </div>
        <div class="booking-details">
          <span>拍摄类型: {{ booking.shoot_type }}</span>
          <span>金额: ¥{{ booking.total_amount }}</span>
        </div>
        <div :class="['badge', booking.status]">{{ formatStatus(booking.status) }}</div>
        <div class="booking-actions">
          <button
            v-if="booking.status === 'pending'"
            class="btn-success"
            @click="handleAction(booking.id, 'approve')"
          >确认</button>
          <button
            v-if="booking.status === 'pending'"
            class="btn-danger"
            @click="handleAction(booking.id, 'reject')"
          >拒绝</button>
          <button
            v-if="booking.status === 'approved'"
            class="btn-primary"
            @click="handleAction(booking.id, 'complete')"
          >完成</button>
          <button
            v-if="booking.status !== 'completed' && booking.status !== 'rejected'"
            class="btn-warning"
            @click="handleAction(booking.id, 'cancel')"
          >取消</button>
        </div>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <h3>创建预约</h3>
        <form @submit.prevent="createBooking">
          <label>
            选择套餐
            <select v-model="form.package_id" required>
              <option value="">选择套餐</option>
              <option v-for="p in packages" :key="p.id" :value="p.id">
                {{ p.name }} - ¥{{ p.price }}
              </option>
            </select>
          </label>
          <label>
            选择摄影师
            <select v-model="form.photographer_id" required>
              <option value="">选择摄影师</option>
              <option v-for="p in photographers" :key="p.id" :value="p.id">
                {{ p.username }}
              </option>
            </select>
          </label>
          <label>
            预约时间
            <input v-model="form.booking_time" type="datetime-local" required />
          </label>
          <label>
            拍摄类型
            <input v-model="form.shoot_type" type="text" placeholder="如：婚纱摄影" />
          </label>
          <label>
            备注
            <textarea v-model="form.notes"></textarea>
          </label>
          <div class="modal-actions">
            <button type="button" class="btn-secondary" @click="closeModal">取消</button>
            <button type="submit" class="btn-primary">创建</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { bookingsApi } from "../api/bookings";
import { packagesApi } from "../api/packages";
import { usersApi } from "../api/users";

const bookings = ref([]);
const packages = ref([]);
const photographers = ref([]);
const loading = ref(false);
const statusFilter = ref("");
const showCreateModal = ref(false);

const form = ref({
  package_id: "",
  photographer_id: "",
  booking_time: "",
  duration: 0,
  shoot_type: "",
  notes: "",
  total_amount: 0,
});

const filteredBookings = computed(() => {
  if (!statusFilter.value) return bookings.value;
  return bookings.value.filter((b) => b.status === statusFilter.value);
});

function formatStatus(status) {
  const statusMap = {
    pending: "待确认",
    approved: "已确认",
    rejected: "已拒绝",
    completed: "已完成",
    cancelled: "已取消",
  };
  return statusMap[status] || status;
}

async function loadBookings() {
  loading.value = true;
  try {
    const result = await bookingsApi.getBookings();
    if (result.success) {
      bookings.value = result.data;
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载预约失败");
  } finally {
    loading.value = false;
  }
}

async function loadPackages() {
  try {
    const result = await packagesApi.getPackages();
    if (result.success) {
      packages.value = result.data.filter((p) => p.is_active);
    }
  } catch (err) {
    console.error("加载套餐失败:", err);
  }
}

async function loadPhotographers() {
  try {
    const result = await usersApi.getUsers();
    if (result.success) {
      photographers.value = result.data.filter((u) => u.role === "photographer");
    }
  } catch (err) {
    console.error("加载摄影师失败:", err);
  }
}

async function createBooking() {
  const pkg = packages.value.find((p) => p.id === parseInt(form.value.package_id));
  if (pkg) {
    form.value.duration = pkg.duration;
    form.value.total_amount = pkg.price;
  }

  try {
    const result = await bookingsApi.createBooking(form.value);
    if (result.success) {
      closeModal();
      loadBookings();
    } else {
      alert(result.detail || "创建失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "创建失败");
  }
}

async function handleAction(bookingId, action) {
  const actions = {
    approve: bookingsApi.approveBooking,
    reject: bookingsApi.rejectBooking,
    complete: bookingsApi.completeBooking,
    cancel: bookingsApi.cancelBooking,
  };

  const confirmMessages = {
    approve: "确认该预约？",
    reject: "拒绝该预约？",
    complete: "标记为已完成？",
    cancel: "取消该预约？",
  };

  if (!confirm(confirmMessages[action])) return;

  try {
    const result = await actions[action](bookingId);
    if (result.success) {
      loadBookings();
    } else {
      alert(result.detail || "操作失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "操作失败");
  }
}

function closeModal() {
  showCreateModal.value = false;
  form.value = {
    package_id: "",
    photographer_id: "",
    booking_time: "",
    duration: 0,
    shoot_type: "",
    notes: "",
    total_amount: 0,
  };
}

onMounted(() => {
  loadBookings();
  loadPackages();
  loadPhotographers();
});
</script>

<style scoped>
.bookings {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.toolbar {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
.toolbar select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}
.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.btn-secondary {
  background: #e5e7eb;
  color: #374151;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.btn-danger {
  background: #dc2626;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.btn-success {
  background: #22c55e;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.btn-warning {
  background: #f59e0b;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.loading,
.empty {
  padding: 48px;
  text-align: center;
  background: #fff;
  border-radius: 12px;
  color: #6b7280;
}
.bookings-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.booking-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
}
.booking-info {
  flex: 1;
}
.booking-title {
  font-weight: 500;
  color: #1f2937;
}
.booking-subtitle {
  font-size: 13px;
  color: #6b7280;
  margin-top: 4px;
}
.booking-details {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #4b5563;
}
.badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}
.badge.pending {
  background: #fef3c7;
  color: #b45309;
}
.badge.approved {
  background: #dcfce7;
  color: #16a34a;
}
.badge.rejected {
  background: #fee2e2;
  color: #dc2626;
}
.badge.completed {
  background: #dbeafe;
  color: #1d4ed8;
}
.badge.cancelled {
  background: #e5e7eb;
  color: #6b7280;
}
.booking-actions {
  display: flex;
  gap: 8px;
}
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
}
.modal-content {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  width: 400px;
}
.modal-content h3 {
  margin: 0 0 16px;
}
.modal-content label {
  display: block;
  margin-bottom: 12px;
}
.modal-content input,
.modal-content textarea,
.modal-content select {
  width: 100%;
  padding: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  margin-top: 4px;
}
.modal-content textarea {
  resize: vertical;
  min-height: 80px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>
