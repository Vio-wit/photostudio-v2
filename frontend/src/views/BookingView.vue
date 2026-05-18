<template>
  <div class="booking-view">
    <div class="tabs">
      <button :class="{ active: activeTab === 'all' }" @click="activeTab = 'all'">全部预约</button>
      <button :class="{ active: activeTab === 'my' }" @click="activeTab = 'my'">我的预约</button>
    </div>

    <div class="toolbar">
      <select v-model="statusFilter">
        <option value="">全部状态</option>
        <option value="pending">待确认</option>
        <option value="approved">已确认</option>
        <option value="rejected">已拒绝</option>
        <option value="completed">已完成</option>
        <option value="cancelled">已取消</option>
      </select>
      <button class="btn-primary" @click="showCreateModal = true">创建预约</button>
    </div>

    <div class="booking-list">
      <table>
        <thead>
          <tr>
            <th>客户</th>
            <th>套餐</th>
            <th>摄影师</th>
            <th>预约时间</th>
            <th>时长</th>
            <th>状态</th>
            <th>金额</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="booking in filteredBookings" :key="booking.id">
            <td>{{ booking.customer_name }}</td>
            <td>{{ booking.package_name }}</td>
            <td>{{ booking.photographer_name || '-' }}</td>
            <td>{{ formatDateTime(booking.booking_time) }}</td>
            <td>{{ booking.duration }} 分钟</td>
            <td><span :class="['status-badge', booking.status]">{{ statusText[booking.status] }}</span></td>
            <td>¥{{ booking.total_amount }}</td>
            <td>
              <div class="action-buttons">
                <button v-if="booking.status === 'pending'" class="btn-success" @click="approveBooking(booking.id)">确认</button>
                <button v-if="booking.status === 'pending'" class="btn-danger" @click="rejectBooking(booking.id)">拒绝</button>
                <button v-if="booking.status === 'approved'" class="btn-success" @click="completeBooking(booking.id)">完成</button>
                <button v-if="booking.status === 'approved' || booking.status === 'pending'" class="btn-warning" @click="cancelBooking(booking.id)">取消</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="filteredBookings.length === 0" class="empty-state">
        <p>暂无预约记录</p>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal">
        <h3>创建预约</h3>
        <form @submit.prevent="createBooking">
          <div class="form-group">
            <label>选择套餐</label>
            <select v-model="form.package_id" required>
              <option value="">请选择套餐</option>
              <option v-for="pkg in packages" :key="pkg.id" :value="pkg.id">
                {{ pkg.name }} - ¥{{ pkg.price }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>客户名称</label>
            <input 
              v-model="form.customer_name" 
              type="text" 
              placeholder="输入客户名称（未注册用户可直接输入）" 
            />
            <small class="form-hint">如果不填写，将使用当前登录用户作为客户</small>
          </div>
          <div class="form-group">
            <label>预约时间</label>
            <input v-model="form.booking_time" type="datetime-local" required />
          </div>
          <div class="form-group">
            <label>摄影师</label>
            <select v-model="form.photographer_id" @change="handlePhotographerSelect">
              <option value="">请选择摄影师（可选）</option>
              <option value="custom">自定义摄影师名称</option>
              <option v-for="user in photographers" :key="user.id" :value="user.id">
                {{ user.username }}
              </option>
            </select>
            <input 
              v-if="form.photographer_id === 'custom'" 
              v-model="form.photographer_name" 
              type="text" 
              placeholder="输入摄影师名称" 
            />
          </div>
          <div class="form-group">
            <label>拍摄类型</label>
            <input v-model="form.shoot_type" type="text" placeholder="如：婚纱照、个人写真" />
          </div>
          <div class="form-group">
            <label>备注</label>
            <textarea v-model="form.notes" placeholder="其他需求或说明"></textarea>
          </div>
          <div class="form-actions">
            <button type="button" class="btn-secondary" @click="closeModal">取消</button>
            <button type="submit" class="btn-primary">创建</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { bookingsApi } from "../api/bookings";
import { packagesApi } from "../api/packages";
import { usersApi } from "../api/users";

const activeTab = ref("all");
const statusFilter = ref("");
const showCreateModal = ref(false);
const bookings = ref([]);
const packages = ref([]);
const photographers = ref([]);

const form = ref({
  package_id: "",
  customer_name: "",
  booking_time: "",
  photographer_id: "",
  photographer_name: "",
  shoot_type: "",
  notes: "",
});

const statusText = {
  pending: "待确认",
  approved: "已确认",
  rejected: "已拒绝",
  completed: "已完成",
  cancelled: "已取消",
};

const filteredBookings = computed(() => {
  let result = bookings.value;
  if (statusFilter.value) {
    result = result.filter(b => b.status === statusFilter.value);
  }
  return result;
});

const formatDateTime = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
};

const loadBookings = async () => {
  try {
    const endpoint = activeTab.value === "my" ? "my" : "";
    const response = await bookingsApi.getAll(endpoint);
    if (response.success) {
      bookings.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load bookings:", error);
  }
};

const loadPackages = async () => {
  try {
    const response = await packagesApi.getAll();
    if (response.success) {
      packages.value = response.data.filter(p => p.is_active);
    }
  } catch (error) {
    console.error("Failed to load packages:", error);
  }
};

const loadPhotographers = async () => {
  try {
    const response = await usersApi.getPhotographers();
    if (response.success) {
      photographers.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load photographers:", error);
  }
};

const createBooking = async () => {
  try {
    const selectedPackage = packages.value.find(
      (pkg) => pkg.id === Number(form.value.package_id)
    );
    await bookingsApi.create({
      ...form.value,
      package_id: Number(form.value.package_id),
      photographer_id: form.value.photographer_id ? Number(form.value.photographer_id) : null,
      duration: selectedPackage?.duration || 60,
      total_amount: selectedPackage?.price || 0,
    });
    closeModal();
    loadBookings();
  } catch (error) {
    alert(error.response?.data?.detail || "创建失败");
  }
};

const handlePhotographerSelect = () => {
  if (form.value.photographer_id !== 'custom') {
    form.value.photographer_name = '';
  }
};

const closeModal = () => {
  showCreateModal.value = false;
  form.value = {
    package_id: "",
    customer_name: "",
    booking_time: "",
    photographer_id: "",
    photographer_name: "",
    shoot_type: "",
    notes: "",
  };
};

const approveBooking = async (id) => {
  try {
    await bookingsApi.approve(id);
    const booking = bookings.value.find(b => b.id === id);
    if (booking) booking.status = "approved";
  } catch (error) {
    alert(error.response?.data?.detail || "操作失败");
  }
};

const rejectBooking = async (id) => {
  try {
    await bookingsApi.reject(id);
    const booking = bookings.value.find(b => b.id === id);
    if (booking) booking.status = "rejected";
  } catch (error) {
    alert(error.response?.data?.detail || "操作失败");
  }
};

const completeBooking = async (id) => {
  try {
    await bookingsApi.complete(id);
    const booking = bookings.value.find(b => b.id === id);
    if (booking) booking.status = "completed";
  } catch (error) {
    alert(error.response?.data?.detail || "操作失败");
  }
};

const cancelBooking = async (id) => {
  if (!confirm("确定要取消这个预约吗？")) return;
  try {
    await bookingsApi.cancel(id);
    const booking = bookings.value.find(b => b.id === id);
    if (booking) booking.status = "cancelled";
  } catch (error) {
    alert(error.response?.data?.detail || "操作失败");
  }
};

onMounted(() => {
  loadBookings();
  loadPackages();
  loadPhotographers();
});

watch(activeTab, () => {
  loadBookings();
});
</script>

<style scoped>
.booking-view {
  max-width: 1400px;
  margin: 0 auto;
}

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.tabs button {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
  font-size: 14px;
}

.tabs button.active {
  background: #1f5f8b;
  color: #fff;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.toolbar select {
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
}

.booking-list {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: #f8fafc;
}

th, td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid #f1f5f9;
}

th {
  font-weight: 600;
  color: #5b6b7c;
  font-size: 13px;
}

td {
  color: #1f2a37;
  font-size: 14px;
}

.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 20px;
}

.status-badge.pending {
  background: rgba(184, 134, 11, 0.1);
  color: #b8860b;
}

.status-badge.approved {
  background: rgba(35, 139, 69, 0.1);
  color: #238b45;
}

.status-badge.rejected {
  background: rgba(180, 35, 24, 0.1);
  color: #b42318;
}

.status-badge.completed {
  background: rgba(31, 95, 139, 0.1);
  color: #1f5f8b;
}

.status-badge.cancelled {
  background: rgba(148, 163, 184, 0.1);
  color: #94a3b8;
}

.action-buttons {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.btn-secondary {
  background: #f1f5f9;
  color: #1f2a37;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.btn-success {
  background: #dcfce7;
  color: #238b45;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.btn-danger {
  background: #fee2e2;
  color: #b42318;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.btn-warning {
  background: #fef3c7;
  color: #b07a00;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.empty-state {
  text-align: center;
  padding: 60px;
  color: #5b6b7c;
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
  z-index: 1000;
}

.modal {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  width: 90%;
  max-width: 450px;
}

.modal h3 {
  margin: 0 0 20px 0;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-group textarea {
  min-height: 80px;
}

.form-hint {
  display: block;
  margin-top: 4px;
  font-size: 12px;
  color: #64748b;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}
</style>
