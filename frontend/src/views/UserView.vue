<template>
  <div class="user-view">
    <div class="toolbar">
      <button class="btn-primary" @click="openCreateModal">创建用户</button>
    </div>

    <div class="user-list">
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
            <td><span :class="['role-badge', user.role]">{{ roleText[user.role] }}</span></td>
            <td>
              <span :class="['status-badge', user.is_active ? 'active' : 'inactive']">
                {{ user.is_active ? "启用" : "停用" }}
              </span>
            </td>
            <td>{{ formatDate(user.created_at) }}</td>
            <td>
              <div class="action-buttons">
                <button class="btn-secondary" @click="editUser(user)">编辑</button>
                <button
                  :class="[user.is_active ? 'btn-danger' : 'btn-success']"
                  @click="toggleUser(user.id)"
                >
                  {{ user.is_active ? "停用" : "启用" }}
                </button>
                <button v-if="user.id !== currentUserId" class="btn-danger" @click="deleteUser(user.id)">
                  删除
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="users.length === 0" class="empty-state">
        <p>暂无用户</p>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal">
        <h3>{{ editingUser ? "编辑用户" : "创建用户" }}</h3>
        <form @submit.prevent="saveUser">
          <div class="form-group">
            <label>用户名</label>
            <input v-model.trim="form.username" type="text" required placeholder="请输入用户名" />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input v-model.trim="form.email" type="email" placeholder="请输入邮箱" />
          </div>
          <div class="form-group">
            <label>电话</label>
            <input v-model.trim="form.phone" type="tel" placeholder="请输入电话" />
          </div>
          <div class="form-group">
            <label>角色</label>
            <select v-model="form.role">
              <option value="admin">管理员</option>
              <option value="owner">店长</option>
              <option value="photographer">摄影师</option>
              <option value="customer">客户</option>
            </select>
          </div>
          <div class="form-group">
            <label>{{ editingUser ? "新密码（可选）" : "密码" }}</label>
            <input
              v-model="form.password"
              type="password"
              :required="!editingUser"
              placeholder="至少 6 位；留空则不修改"
            />
          </div>
          <div class="password-hint">
            编辑用户时，密码留空表示保持原密码不变。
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
import { usersApi } from "../api/users";
import { useAuthStore } from "../stores/auth";

const users = ref([]);
const showCreateModal = ref(false);
const editingUser = ref(null);

const authStore = useAuthStore();
const currentUserId = ref(authStore.user?.id);

const roleText = {
  admin: "管理员",
  owner: "店长",
  photographer: "摄影师",
  customer: "客户",
};

const form = ref({
  username: "",
  email: "",
  phone: "",
  role: "customer",
  password: "",
});

const formatDate = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleDateString("zh-CN");
};

const loadUsers = async () => {
  try {
    const response = await usersApi.getAll();
    if (response.success) {
      users.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load users:", error);
  }
};

const buildPayload = () => {
  const payload = {
    username: form.value.username,
    email: form.value.email || null,
    phone: form.value.phone || null,
    role: form.value.role,
  };

  if (form.value.password) {
    payload.password = form.value.password;
  }

  return payload;
};

const validateForm = () => {
  if (!editingUser.value && !form.value.password) {
    alert("请输入不少于 6 位的密码");
    return false;
  }

  if (form.value.password && form.value.password.length < 6) {
    alert("密码至少需要 6 位");
    return false;
  }

  return true;
};

const saveUser = async () => {
  if (!validateForm()) return;

  try {
    const payload = buildPayload();
    if (editingUser.value) {
      await usersApi.update(editingUser.value.id, payload);
    } else {
      await usersApi.create(payload);
    }
    closeModal();
    loadUsers();
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "保存失败");
  }
};

const closeModal = () => {
  showCreateModal.value = false;
  editingUser.value = null;
  form.value = {
    username: "",
    email: "",
    phone: "",
    role: "customer",
    password: "",
  };
};

const openCreateModal = () => {
  closeModal();
  showCreateModal.value = true;
};

const editUser = (user) => {
  editingUser.value = user;
  form.value = {
    username: user.username,
    email: user.email || "",
    phone: user.phone || "",
    role: user.role,
    password: "",
  };
  showCreateModal.value = true;
};

const toggleUser = async (id) => {
  const user = users.value.find((item) => item.id === id);
  if (!user) return;

  try {
    await usersApi.update(id, { is_active: !user.is_active });
    user.is_active = !user.is_active;
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "操作失败");
  }
};

const deleteUser = async (id) => {
  if (!confirm("确定要删除这个用户吗？")) return;

  try {
    await usersApi.delete(id);
    users.value = users.value.filter((user) => user.id !== id);
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "删除失败");
  }
};

onMounted(() => {
  loadUsers();
});
</script>

<style scoped>
.user-view {
  max-width: 1200px;
  margin: 0 auto;
}

.toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 20px;
}

.user-list {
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

th,
td {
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

.role-badge,
.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 20px;
}

.role-badge.admin {
  background: rgba(180, 35, 24, 0.1);
  color: #b42318;
}

.role-badge.owner {
  background: rgba(31, 95, 139, 0.1);
  color: #1f5f8b;
}

.role-badge.photographer {
  background: rgba(35, 139, 69, 0.1);
  color: #238b45;
}

.role-badge.customer {
  background: rgba(184, 134, 11, 0.1);
  color: #b8860b;
}

.status-badge.active {
  background: rgba(35, 139, 69, 0.1);
  color: #238b45;
}

.status-badge.inactive {
  background: rgba(148, 163, 184, 0.1);
  color: #94a3b8;
}

.action-buttons {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.btn-primary,
.btn-secondary,
.btn-danger,
.btn-success {
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
}

.btn-secondary {
  background: #f1f5f9;
  color: #1f2a37;
}

.btn-danger {
  background: #fee2e2;
  color: #b42318;
}

.btn-success {
  background: #dcfce7;
  color: #238b45;
}

.empty-state {
  text-align: center;
  padding: 60px;
  color: #5b6b7c;
}

.modal-overlay {
  position: fixed;
  inset: 0;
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
  max-width: 420px;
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
.form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
}

.password-hint {
  margin-top: -6px;
  color: #667085;
  font-size: 12px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}
</style>
