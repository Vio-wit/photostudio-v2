<template>
  <div class="package-view">
    <div class="toolbar">
      <button class="btn-primary" @click="showCreateModal = true">创建套餐</button>
    </div>

    <div class="package-grid">
      <div v-for="pkg in packages" :key="pkg.id" class="package-card">
        <div class="package-header">
          <h3>{{ pkg.name }}</h3>
          <span :class="['status-badge', pkg.is_active ? 'active' : 'inactive']">
            {{ pkg.is_active ? '启用' : '停用' }}
          </span>
        </div>
        <p class="package-desc">{{ pkg.description }}</p>
        <div class="package-info">
          <div class="info-item">
            <span class="label">价格</span>
            <span class="value">¥{{ pkg.price }}</span>
          </div>
          <div class="info-item">
            <span class="label">时长</span>
            <span class="value">{{ pkg.duration }} 分钟</span>
          </div>
          <div class="info-item">
            <span class="label">照片数量</span>
            <span class="value">{{ pkg.photo_count }} 张</span>
          </div>
        </div>
        <div class="package-actions">
          <button class="btn-secondary" @click="editPackage(pkg)">编辑</button>
          <button 
            :class="['btn-toggle', pkg.is_active ? 'btn-danger' : 'btn-success']" 
            @click="togglePackage(pkg.id)"
          >
            {{ pkg.is_active ? '停用' : '启用' }}
          </button>
          <button class="btn-danger" @click="deletePackage(pkg.id)">删除</button>
        </div>
      </div>
    </div>

    <div v-if="packages.length === 0" class="empty-state">
      <p>暂无套餐</p>
      <button class="btn-primary" @click="showCreateModal = true">创建套餐</button>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal">
        <h3>{{ editingPackage ? '编辑套餐' : '创建套餐' }}</h3>
        <form @submit.prevent="savePackage">
          <div class="form-group">
            <label>套餐名称</label>
            <input v-model="form.name" type="text" required placeholder="请输入套餐名称" />
          </div>
          <div class="form-group">
            <label>套餐描述</label>
            <textarea v-model="form.description" placeholder="请输入套餐描述"></textarea>
          </div>
          <div class="form-group">
            <label>价格</label>
            <input v-model.number="form.price" type="number" required min="0" placeholder="请输入价格" />
          </div>
          <div class="form-group">
            <label>时长（分钟）</label>
            <input v-model.number="form.duration" type="number" required min="1" placeholder="请输入时长" />
          </div>
          <div class="form-group">
            <label>照片数量</label>
            <input v-model.number="form.photo_count" type="number" required min="1" placeholder="请输入照片数量" />
          </div>
          <div class="form-actions">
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
const showCreateModal = ref(false);
const editingPackage = ref(null);

const form = ref({
  name: "",
  description: "",
  price: 0,
  duration: 60,
  photo_count: 30,
});

const loadPackages = async () => {
  try {
    const response = await packagesApi.getAll();
    if (response.success) {
      packages.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load packages:", error);
  }
};

const savePackage = async () => {
  try {
    if (editingPackage.value) {
      await packagesApi.update(editingPackage.value.id, form.value);
    } else {
      await packagesApi.create(form.value);
    }
    closeModal();
    loadPackages();
  } catch (error) {
    alert(error.response?.data?.detail || "保存失败");
  }
};

const closeModal = () => {
  showCreateModal.value = false;
  editingPackage.value = null;
  form.value = { name: "", description: "", price: 0, duration: 60, photo_count: 30 };
};

const editPackage = (pkg) => {
  editingPackage.value = pkg;
  form.value = {
    name: pkg.name,
    description: pkg.description,
    price: pkg.price,
    duration: pkg.duration,
    photo_count: pkg.photo_count,
  };
  showCreateModal.value = true;
};

const togglePackage = async (id) => {
  const pkg = packages.value.find(p => p.id === id);
  if (!pkg) return;
  try {
    await packagesApi.update(id, { is_active: !pkg.is_active });
    pkg.is_active = !pkg.is_active;
  } catch (error) {
    alert(error.response?.data?.detail || "操作失败");
  }
};

const deletePackage = async (id) => {
  if (!confirm("确定要删除这个套餐吗？")) return;
  try {
    await packagesApi.delete(id);
    packages.value = packages.value.filter(p => p.id !== id);
  } catch (error) {
    alert(error.response?.data?.detail || "删除失败");
  }
};

onMounted(() => {
  loadPackages();
});
</script>

<style scoped>
.package-view {
  max-width: 1200px;
  margin: 0 auto;
}

.toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 20px;
}

.package-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.package-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.package-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.package-header h3 {
  margin: 0;
  font-size: 16px;
}

.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 20px;
}

.status-badge.active {
  background: rgba(35, 139, 69, 0.1);
  color: #238b45;
}

.status-badge.inactive {
  background: rgba(148, 163, 184, 0.1);
  color: #94a3b8;
}

.package-desc {
  margin: 0 0 16px 0;
  color: #5b6b7c;
  font-size: 14px;
}

.package-info {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
}

.info-item {
  flex: 1;
  text-align: center;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
}

.info-item .label {
  display: block;
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 4px;
}

.info-item .value {
  font-size: 16px;
  font-weight: 600;
  color: #1f2a37;
}

.package-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.btn-secondary {
  background: #f1f5f9;
  color: #1f2a37;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.btn-danger {
  background: #fee2e2;
  color: #b42318;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.btn-success {
  background: #dcfce7;
  color: #238b45;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.empty-state {
  text-align: center;
  padding: 60px;
  background: #fff;
  border-radius: 12px;
  color: #5b6b7c;
}

.empty-state button {
  margin-top: 16px;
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
  max-width: 400px;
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
.form-group textarea {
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

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}
</style>