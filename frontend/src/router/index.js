import { createRouter, createWebHistory } from "vue-router";
import LoginView from "../views/LoginView.vue";
import GalleryView from "../views/GalleryView.vue";
import Layout from "../components/Layout.vue";
import DashboardView from "../views/DashboardView.vue";
import ProjectView from "../views/ProjectView.vue";
import PhotoView from "../views/PhotoView.vue";
import AlbumView from "../views/AlbumView.vue";
import ShareView from "../views/ShareView.vue";
import PackageView from "../views/PackageView.vue";
import BookingView from "../views/BookingView.vue";
import UserView from "../views/UserView.vue";

const routes = [
  { path: "/", redirect: "/login" },
  { path: "/login", name: "login", component: LoginView },
  {
    path: "/customer/gallery/:key",
    name: "gallery",
    component: GalleryView,
  },
  {
    path: "/admin",
    component: Layout,
    meta: { requiresAuth: true },
    children: [
      { path: "", redirect: "dashboard" },
      { path: "dashboard", name: "dashboard", component: DashboardView },
      { path: "projects", name: "projects", component: ProjectView },
      { path: "photos", name: "photos", component: PhotoView },
      { path: "albums", name: "albums", component: AlbumView },
      { path: "shares", name: "shares", component: ShareView },
      { path: "packages", name: "packages", component: PackageView },
      { path: "bookings", name: "bookings", component: BookingView },
      { path: "users", name: "users", component: UserView, meta: { requiresAdmin: true } },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("photostudio_token");
  const isAuthenticated = !!token;

  if (to.meta.requiresAuth && !isAuthenticated) {
    next("/login");
    return;
  }

  if (to.meta.requiresAdmin) {
    const user = JSON.parse(localStorage.getItem("photostudio_user") || "{}");
    if (user.role !== "admin") {
      next("/admin/dashboard");
      return;
    }
  }

  if (to.path === "/login" && isAuthenticated) {
    next("/admin/dashboard");
    return;
  }

  next();
});

export default router;
