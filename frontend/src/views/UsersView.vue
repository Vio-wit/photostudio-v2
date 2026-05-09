<template>
  <div class="users">
    <div class="toolbar">
      <button v-if="isAdmin" class="btn-primary" @click="showCreateModal = true">+ 创建用户</button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="users.length === 0" class="empty">
      <p>暂无用户</p>
    </div>

    <div v-else class="users-table">
      <table>
        <thead>
          <tr>
            <th>用户名</th>
            <th>邮箱</th>
            <th>电话</th>
            <th>角色</th>
            <th>状态</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.username }}</td>
            <td>{{ user.email || "-" }}</td>
            <td>{{ user.phone || "-" }}</td>
            <td>
              <span :class="['badge', user.role]">{{ formatRole(user.role) }}</span>
            </td>
            <td>
              <span :class="['badge', user.is_active ? 'active' : 'disabled']">
                {{ user.is_active ? '启用' : '禁用' }}
              </span>
            </td>
            <td>{{ user.created_at }}</td>
            <td class="actions">
              <button class="btn-secondary" @click="editUser(user)">编辑</button>
              <button
                v-if="isAdmin"
                :class="user.is_active ? 'btn-warning' : 'btn-success'"
                @click="toggleActive(user.id, !user.is_active)"
              >
                {{ user.is_active ? '禁用' : '启用' }}
              </button>
              <button
                v-if="isAdmin && user.id !== currentUserId"
                class="btn-danger"
                @click="deleteUser(user.id)"
              >删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <h3>{{ editingUser ? '编辑用户' : '创建用户' }}</h3>
        <form @submit.prevent="saveUser">
          <label>
            用户名
            <input v-model="form.username" type="text" required />
          </label>
          <label>
            密码
            <input v-model="form.password" type="password" :required="!editingUser" @blur="validatePassword" />
            <span v-if="editingUser" class="hint">留空则不修改密码</span>
            <span v-if="passwordError" class="error">{{ passwordError }}</span>
          </label>
          <label>
            邮箱
            <input v-model="form.email" type="email" />
          </label>
          <label>
            电话
            <input v-model="form.phone" type="tel" />
          </label>
          <label v-if="isAdmin">
            角色
            <select v-model="form.role">
              <option value="admin">管理员</option>
              <option value="owner">所有者</option>
              <option value="photographer">摄影师</option>
              <option value="customer">客户</option>
            </select>
          </label>
          <label v-if="isAdmin" class="checkbox-label">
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
import { ref, computed, onMounted } from "vue";
import { usersApi } from "../api/users";
import { useAuthStore } from "../stores/auth";

const users = ref([]);
const loading = ref(false);
const showCreateModal = ref(false);
const editingUser = ref(null);

const authStore = useAuthStore();

const form = ref({
  username: "",
  password: "",
  email: "",
  phone: "",
  role: "customer",
  is_active: true,
});

const passwordError = ref("");

const isAdmin = computed(() => authStore.user?.role === "admin");
const currentUserId = computed(() => authStore.user?.id);

function formatRole(role) {
  const roles = {
    admin: "管理员",
    owner: "所有者",
    photographer: "摄影师",
    customer: "客户",
  };
  return roles[role] || role;
}

function validatePassword() {
  if (form.value.password && form.value.password.length < 6) {
    passwordError.value = "密码长度不能少于6位";
  } else {
    passwordError.value = "";
  }
}

async function loadUsers() {
  loading.value = true;
  try {
    const result = await usersApi.getUsers();
    if (result.success) {
      users.value = result.data;
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载用户失败");
  } finally {
    loading.value = false;
  }
}

function editUser(user) {
  editingUser.value = user;
  form.value = {
    username: user.username,
    password: "",
    email: user.email || "",
    phone: user.phone || "",
    role: user.role,
    is_active: user.is_active,
  };
  showCreateModal.value = true;
}

async function saveUser() {
  if (!editingUser.value && form.value.password.length < 6) {
    passwordError.value = "密码长度不能少于6位";
    return;
  }

  const data = { ...form.value };
  if (!data.password) {
    delete data.password;
  }

  try {
    let result;
    if (editingUser.value) {
      result = await usersApi.updateUser(editingUser.value.id, data);
    } else {
      result = await usersApi.createUser(data);
    }
    if (result.success) {
      closeModal();
      loadUsers();
    } else {
      alert(result.detail || "保存失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "保存失败");
  }
}

async function toggleActive(id, isActive) {
  try {
    const result = await usersApi.updateUser(id, { is_active: isActive });
    if (result.success) {
      loadUsers();
    } else {
      alert(result.detail || "操作失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "操作失败");
  }
}

async function deleteUser(id) {
  if (!confirm("确定要删除这个用户吗？")) return;
  try {
    const result = await usersApi.deleteUser(id);
    if (result.success) {
      loadUsers();
    } else {
      alert(result.detail || "删除失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "删除失败");
  }
}

function closeModal() {
  showCreateModal.value = false;
  editingUser.value = null;
  form.value = {
    username: "",
    password: "",
    email: "",
    phone: "",
    role: "customer",
    is_active: true,
  };
}

onMounted(() => {
  loadUsers();
});
</script>

<style scoped>
.users {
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
  padding: 6px 12px;
  cursor: pointer;
}
.btn-danger {
  background: #dc2626;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 6px 12px;
  cursor: pointer;
}
.btn-warning {
  background: #f59e0b;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 6px 12px;
  cursor: pointer;
}
.btn-success {
  background: #22c55e;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 6px 12px;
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
.users-table {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
}
.users-table table {
  width: 100%;
  border-collapse: collapse;
}
.users-table th,
.users-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #e5e7eb;
}
.users-table th {
  background: #f9fafb;
  font-weight: 500;
  color: #1f2937;
}
.badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.badge.admin {
  background: #ef4444;
  color: #fff;
}
.badge.owner {
  background: #3b82f6;
  color: #fff;
}
.badge.photographer {
  background: #8b5cf6;
  color: #fff;
}
.badge.customer {
  background: #22c55e;
  color: #fff;
}
.badge.active {
  background: #dcfce7;
  color: #16a34a;
}
.badge.disabled {
  background: #fee2e2;
  color: #dc2626;
}
.actions {
  display: flex;
  gap: 6px;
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
.modal-content select {
  width: 100%;
  padding: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  margin-top: 4px;
}
.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
}
.hint {
  display: block;
  font-size: 12px;
  color: #9ca3af;
  margin-top: 4px;
}
.error {
  display: block;
  font-size: 12px;
  color: #dc2626;
  margin-top: 4px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>
