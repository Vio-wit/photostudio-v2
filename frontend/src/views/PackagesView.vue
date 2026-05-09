<template>
  <div class="packages">
    <div class="toolbar">
      <button class="btn-primary" @click="showCreateModal = true">+ 创建套餐</button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="packages.length === 0" class="empty">
      <p>暂无套餐</p>
    </div>

    <div v-else class="packages-grid">
      <div v-for="pkg in packages" :key="pkg.id" class="package-card">
        <div class="package-header">
          <h3>{{ pkg.name }}</h3>
          <span :class="['badge', pkg.is_active ? 'active' : 'disabled']">
            {{ pkg.is_active ? '启用' : '停用' }}
          </span>
        </div>
        <p class="package-desc">{{ pkg.description }}</p>
        <div class="package-info">
          <div class="info-item">
            <span class="info-label">价格</span>
            <span class="info-value">¥{{ pkg.price }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">时长</span>
            <span class="info-value">{{ pkg.duration }}分钟</span>
          </div>
          <div class="info-item">
            <span class="info-label">照片数</span>
            <span class="info-value">{{ pkg.photo_count }}张</span>
          </div>
        </div>
        <div class="package-actions">
          <button class="btn-secondary" @click="editPackage(pkg)">编辑</button>
          <button
            :class="pkg.is_active ? 'btn-warning' : 'btn-success'"
            @click="toggleActive(pkg.id, !pkg.is_active)"
          >
            {{ pkg.is_active ? '停用' : '启用' }}
          </button>
          <button class="btn-danger" @click="deletePackage(pkg.id)">删除</button>
        </div>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <h3>{{ editingPackage ? '编辑套餐' : '创建套餐' }}</h3>
        <form @submit.prevent="savePackage">
          <label>
            套餐名称
            <input v-model="form.name" type="text" required />
          </label>
          <label>
            套餐描述
            <textarea v-model="form.description"></textarea>
          </label>
          <label>
            价格
            <input v-model.number="form.price" type="number" required />
          </label>
          <label>
            服务时长（分钟）
            <input v-model.number="form.duration" type="number" required />
          </label>
          <label>
            照片数量
            <input v-model.number="form.photo_count" type="number" required />
          </label>
          <label class="checkbox-label">
            <input v-model="form.is_active" type="checkbox" />
            <span>启用</span>
          </label>
          <div class="modal-actions">
            <button type="button" class="btn-secondary" @click="closeModal">取消</button>
            <button type="submit" class="btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { packagesApi } from "../api/packages";

const packages = ref([]);
const loading = ref(false);
const showCreateModal = ref(false);
const editingPackage = ref(null);

const form = ref({
  name: "",
  description: "",
  price: 0,
  duration: 0,
  photo_count: 0,
  is_active: true,
});

async function loadPackages() {
  loading.value = true;
  try {
    const result = await packagesApi.getPackages();
    if (result.success) {
      packages.value = result.data;
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载套餐失败");
  } finally {
    loading.value = false;
  }
}

function editPackage(pkg) {
  editingPackage.value = pkg;
  form.value = {
    name: pkg.name,
    description: pkg.description,
    price: pkg.price,
    duration: pkg.duration,
    photo_count: pkg.photo_count,
    is_active: pkg.is_active,
  };
  showCreateModal.value = true;
}

async function savePackage() {
  try {
    let result;
    if (editingPackage.value) {
      result = await packagesApi.updatePackage(editingPackage.value.id, form.value);
    } else {
      result = await packagesApi.createPackage(form.value);
    }
    if (result.success) {
      closeModal();
      loadPackages();
    } else {
      alert(result.detail || "保存失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "保存失败");
  }
}

async function toggleActive(id, isActive) {
  try {
    const result = await packagesApi.updatePackage(id, { is_active: isActive });
    if (result.success) {
      loadPackages();
    } else {
      alert(result.detail || "操作失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "操作失败");
  }
}

async function deletePackage(id) {
  if (!confirm("确定要删除这个套餐吗？")) return;
  try {
    const result = await packagesApi.deletePackage(id);
    if (result.success) {
      loadPackages();
    } else {
      alert(result.detail || "删除失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "删除失败");
  }
}

function closeModal() {
  showCreateModal.value = false;
  editingPackage.value = null;
  form.value = {
    name: "",
    description: "",
    price: 0,
    duration: 0,
    photo_count: 0,
    is_active: true,
  };
}

onMounted(() => {
  loadPackages();
});
</script>

<style scoped>
.packages {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.toolbar {
  display: flex;
  justify-content: flex-end;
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
.btn-warning {
  background: #f59e0b;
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
.loading,
.empty {
  padding: 48px;
  text-align: center;
  background: #fff;
  border-radius: 12px;
  color: #6b7280;
}
.packages-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}
.package-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}
.package-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.package-header h3 {
  margin: 0;
  font-size: 16px;
}
.badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.badge.active {
  background: #dcfce7;
  color: #16a34a;
}
.badge.disabled {
  background: #fee2e2;
  color: #dc2626;
}
.package-desc {
  margin: 0 0 12px;
  font-size: 14px;
  color: #6b7280;
}
.package-info {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 12px;
  padding: 12px;
  background: #f9fafb;
  border-radius: 8px;
}
.info-item {
  text-align: center;
}
.info-label {
  display: block;
  font-size: 12px;
  color: #9ca3af;
}
.info-value {
  display: block;
  font-size: 18px;
  font-weight: bold;
  color: #1f2937;
}
.package-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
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
.modal-content textarea {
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
.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>
