import axios from "axios";
import type {
  Address,
  AddressCreatePayload,
  AIChatMessageOut,
  AIChatResponse,
  CartItem,
  CartItemAddPayload,
  Category,
  CategoryCreatePayload,
  CategoryFieldCreatePayload,
  CategoryUpdatePayload,
  ChatConversation,
  ChatMessage,
  CheckoutPayload,
  CheckoutResult,
  DeliveryOption,
  FilterResponse,
  LoginPayload,
  Market,
  MarketCreatePayload,
  MarketUpdatePayload,
  Notification,
  Order,
  Product,
  ProductCreatePayload,
  ProductListResponse,
  ProductRecommendation,
  ProductUpdatePayload,
  ProductVariant,
  ProductVariantPayload,
  ProfileUpdatePayload,
  Review,
  ReviewCreatePayload,
  SignupPayload,
  Token,
  User,
} from "./types";


const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      if (!window.location.pathname.startsWith("/login")) {
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

/* ───────────────────────── Auth ────────────────────────── */

export const authApi = {
  signup: (data: SignupPayload) =>
    api.post<User>("/auth/signup", data).then((r) => r.data),

  login: (data: LoginPayload) =>
    api.post<Token>("/auth/login", data).then((r) => r.data),

  me: () => api.get<User>("/auth/me").then((r) => r.data),

  updateProfile: (data: ProfileUpdatePayload) =>
    api.patch<User>("/auth/me", data).then((r) => r.data),

  refresh: (refresh_token: string) =>
    api.post<Token>("/auth/refresh", { refresh_token }).then((r) => r.data),
};

/* ───────────────────────── Main / Discovery ────────────── */

export const mainApi = {
  products: (params?: Record<string, unknown>) =>
    api.get<ProductListResponse>("/main/products", { params }).then((r) => r.data),

  search: (params?: Record<string, unknown>) =>
    api.get<ProductListResponse>("/main/search", { params }).then((r) => r.data),

  filters: () =>
    api.get<FilterResponse>("/main/filters").then((r) => r.data),
};

/* ───────────────────────── Products ────────────────────── */

export const productsApi = {
  list: (params?: Record<string, unknown>) =>
    api.get<Product[]>("/products", { params }).then((r) => r.data),

  get: (id: number) =>
    api.get<Product>(`/products/${id}`).then((r) => r.data),

  create: (data: ProductCreatePayload) =>
    api.post<Product>("/products", data).then((r) => r.data),

  update: (id: number, data: ProductUpdatePayload) =>
    api.patch<Product>(`/products/${id}`, data).then((r) => r.data),

  delete: (id: number) =>
    api.delete(`/products/${id}`).then((r) => r.data),

  recommendations: (limit = 12) =>
    api.get<ProductRecommendation[]>("/products/recommendations", { params: { limit } }).then((r) => r.data),

  similar: (id: number, limit = 8) =>
    api.get<ProductRecommendation[]>(`/products/${id}/similar`, { params: { limit } }).then((r) => r.data),

  addImage: (productId: number, data: { image_url: string; alt_text?: string; sort_order?: number; is_primary?: boolean }) =>
    api.post(`/products/${productId}/images`, data).then((r) => r.data),

  deleteImage: (productId: number, imageId: number) =>
    api.delete(`/products/${productId}/images/${imageId}`).then((r) => r.data),

  addVariant: (productId: number, data: ProductVariantPayload & { sku: string }) =>
    api.post<ProductVariant>(`/products/${productId}/variants`, data).then((r) => r.data),

  updateVariant: (productId: number, variantId: number, data: ProductVariantPayload) =>
    api.patch<ProductVariant>(`/products/${productId}/variants/${variantId}`, data).then((r) => r.data),

  deleteVariant: (productId: number, variantId: number) =>
    api.delete(`/products/${productId}/variants/${variantId}`).then((r) => r.data),
};

/* ───────────────────────── Markets ─────────────────────── */

export const marketsApi = {
  list: (active_only = true) =>
    api.get<Market[]>("/markets", { params: { active_only } }).then((r) => r.data),

  get: (id: number) =>
    api.get<Market>(`/markets/${id}`).then((r) => r.data),

  mine: () =>
    api.get<Market[]>("/markets/mine").then((r) => r.data),

  create: (data: MarketCreatePayload) =>
    api.post<Market>("/markets", data).then((r) => r.data),

  update: (id: number, data: MarketUpdatePayload) =>
    api.patch<Market>(`/markets/${id}`, data).then((r) => r.data),

  delete: (id: number) =>
    api.delete(`/markets/${id}`).then((r) => r.data),
};

/* ───────────────────────── Cart ────────────────────────── */

export const cartApi = {
  list: () =>
    api.get<CartItem[]>("/cart").then((r) => r.data),

  add: (data: CartItemAddPayload) =>
    api.post<CartItem>("/cart", data).then((r) => r.data),

  updateQuantity: (itemId: number, quantity: number) =>
    api.patch<CartItem>(`/cart/${itemId}`, null, { params: { quantity } }).then((r) => r.data),

  remove: (itemId: number) =>
    api.delete(`/cart/${itemId}`).then((r) => r.data),

  clear: () =>
    api.delete("/cart").then((r) => r.data),
};

/* ───────────────────────── Orders ──────────────────────── */

export const ordersApi = {
  list: () =>
    api.get<Order[]>("/orders").then((r) => r.data),

  get: (id: number) =>
    api.get<Order>(`/orders/${id}`).then((r) => r.data),

  checkout: (data: CheckoutPayload) =>
    api.post<CheckoutResult>("/orders/checkout", data).then((r) => r.data),

  cancel: (id: number) =>
    api.post<Order>(`/orders/${id}/cancel`).then((r) => r.data),

  sellerOrders: (market_id?: number) =>
    api.get<Order[]>("/seller/orders", { params: market_id ? { market_id } : {} }).then((r) => r.data),

  sellerUpdateStatus: (orderId: number, new_status: string) =>
    api.patch<Order>(`/seller/orders/${orderId}/status`, null, { params: { new_status } }).then((r) => r.data),
};

/* ───────────────────────── Reviews ─────────────────────── */

export const reviewsApi = {
  listByProduct: (productId: number) =>
    api.get<Review[]>(`/reviews/product/${productId}`).then((r) => r.data),

  create: (data: ReviewCreatePayload) =>
    api.post<Review>("/reviews", data).then((r) => r.data),

  delete: (id: number) =>
    api.delete(`/reviews/${id}`).then((r) => r.data),
};

/* ───────────────────────── Delivery ────────────────────── */

export const deliveryApi = {
  addresses: () =>
    api.get<Address[]>("/delivery/addresses").then((r) => r.data),

  createAddress: (data: AddressCreatePayload) =>
    api.post<Address>("/delivery/addresses", data).then((r) => r.data),

  updateAddress: (id: number, data: AddressCreatePayload) =>
    api.put<Address>(`/delivery/addresses/${id}`, data).then((r) => r.data),

  deleteAddress: (id: number) =>
    api.delete(`/delivery/addresses/${id}`).then((r) => r.data),

  options: () =>
    api.get<DeliveryOption[]>("/delivery/options").then((r) => r.data),
};

/* ───────────────────────── Categories ──────────────────── */

export const categoriesApi = {
  list: (include_inactive = false) =>
    api.get<Category[]>("/categories", { params: { include_inactive } }).then((r) => r.data),

  get: (id: number) =>
    api.get<Category>(`/categories/${id}`).then((r) => r.data),

  fields: (id: number) =>
    api.get(`/categories/${id}/fields`).then((r) => r.data),

  create: (data: CategoryCreatePayload) =>
    api.post<Category>("/categories", data).then((r) => r.data),

  update: (id: number, data: CategoryUpdatePayload) =>
    api.patch<Category>(`/categories/${id}`, data).then((r) => r.data),

  delete: (id: number) =>
    api.delete(`/categories/${id}`).then((r) => r.data),

  createField: (categoryId: number, data: CategoryFieldCreatePayload) =>
    api.post(`/categories/${categoryId}/fields`, data).then((r) => r.data),
};

/* ───────────────────────── Notifications ───────────────── */

export const notificationsApi = {
  list: () =>
    api.get<Notification[]>("/notifications").then((r) => r.data),
};

/* ───────────────────────── Chat: Seller ↔ Buyer ────────── */

export const chatApi = {
  startConversation: (data: { seller_id: number; product_id?: number }) =>
    api.post<ChatConversation>("/chat/conversations", data).then((r) => r.data),

  listConversations: () =>
    api.get<ChatConversation[]>("/chat/conversations").then((r) => r.data),

  getConversation: (convId: number) =>
    api.get<ChatConversation>(`/chat/conversations/${convId}`).then((r) => r.data),

  sendMessage: (convId: number, content: string) =>
    api.post<ChatMessage>(`/chat/conversations/${convId}/messages`, { content }).then((r) => r.data),
};

/* ───────────────────────── Chat: AI Assistant ───────────── */

export const aiChatApi = {
  send: (message: string) =>
    api.post<AIChatResponse>("/ai/chat", { message }).then((r) => r.data),

  history: () =>
    api.get<AIChatMessageOut[]>("/ai/chat/history").then((r) => r.data),

  clearHistory: () =>
    api.delete("/ai/chat/history").then((r) => r.data),
};

export default api
