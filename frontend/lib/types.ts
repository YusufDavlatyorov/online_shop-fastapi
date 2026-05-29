/* ───────────────────────── Enums ───────────────────────── */

export enum UserRole {
  admin = "admin",
  seller = "seller",
  buyer = "buyer",
}

export enum OrderStatus {
  Pending = "Pending",
  Paid = "Paid",
  Processing = "Processing",
  Shipped = "Shipped",
  Delivered = "Delivered",
  Cancelled = "Cancelled",
}

/* ───────────────────────── Auth ────────────────────────── */

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface SignupPayload {
  email: string;
  full_name: string;
  password: string;
  role: UserRole;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface ProfileUpdatePayload {
  full_name?: string;
  email?: string;
}

/* ───────────────────────── Products ────────────────────── */

export interface ProductImage {
  id: number;
  product_id: number;
  image_url: string;
  alt_text: string;
  sort_order: number;
  is_primary: boolean;
}

export interface ProductVariant {
  id: number;
  product_id: number;
  sku: string;
  title: string;
  option1_name: string;
  option1_value: string;
  option2_name: string;
  option2_value: string;
  option3_name: string;
  option3_value: string;
  price_delta: number;
  stock_count: number;
  image_url: string;
  weight_kg: number | null;
  is_active: boolean;
}

export interface Product {
  id: number;
  name: string;
  description: string;
  short_description: string;
  price: number;
  compare_at_price: number | null;
  stock_count: number;
  sku: string;
  barcode: string;
  weight_kg: number | null;
  category: string;
  category_id: number | null;
  brand: string;
  tags: string;
  market_id: number;
  is_active: boolean;
  is_featured: boolean;
  average_rating: number;
  total_reviews: number;
  total_sold: number;
  created_at: string;
  updated_at: string;
  images: ProductImage[];
  variants: ProductVariant[];
}

export interface ProductCreatePayload {
  name: string;
  description?: string;
  short_description?: string;
  price: number;
  compare_at_price?: number;
  stock_count: number;
  sku?: string;
  barcode?: string;
  weight_kg?: number;
  category?: string;
  category_id?: number;
  brand?: string;
  tags?: string;
  market_id: number;
  is_active?: boolean;
  is_featured?: boolean;
  images?: { image_url: string; alt_text?: string; sort_order?: number; is_primary?: boolean }[];
  variants?: {
    sku: string;
    title: string;
    option1_name?: string;
    option1_value?: string;
    price_delta?: number;
    stock_count?: number;
    is_active?: boolean;
  }[];
}

export interface ProductUpdatePayload {
  name?: string;
  description?: string;
  short_description?: string;
  price?: number;
  compare_at_price?: number;
  stock_count?: number;
  sku?: string;
  barcode?: string;
  weight_kg?: number;
  category?: string;
  category_id?: number;
  brand?: string;
  tags?: string;
  is_active?: boolean;
  is_featured?: boolean;
}

export interface ProductVariantPayload {
  sku?: string;
  title: string;
  option1_name?: string;
  option1_value?: string;
  option2_name?: string;
  option2_value?: string;
  option3_name?: string;
  option3_value?: string;
  price_delta?: number;
  stock_count?: number;
  image_url?: string;
  weight_kg?: number;
  is_active?: boolean;
}

export interface ProductRecommendation {
  product: Product;
  score: number;
  reasons: string[];
}

/* ───────────────────────── Markets ─────────────────────── */

export interface Market {
  id: number;
  name: string;
  slug: string;
  description: string;
  short_description: string;
  seller_id: number;
  logo_url: string;
  banner_url: string;
  country: string;
  city: string;
  address: string;
  phone: string;
  email: string;
  website: string;
  average_rating: number;
  total_sales: number;
  is_active: boolean;
  is_verified: boolean;
  return_policy: string;
  shipping_policy: string;
  created_at: string;
  updated_at: string;
}

export interface MarketCreatePayload {
  name: string;
  slug?: string;
  description?: string;
  short_description?: string;
  logo_url?: string;
  banner_url?: string;
  country?: string;
  city?: string;
  address?: string;
  phone?: string;
  email?: string;
  website?: string;
  return_policy?: string;
  shipping_policy?: string;
}

export interface MarketUpdatePayload extends Partial<MarketCreatePayload> {
  is_active?: boolean;
}

/* ───────────────────────── Categories ──────────────────── */

export interface CategoryField {
  id: number;
  category_id: number;
  name: string;
  slug: string;
  field_type: string;
  is_required: boolean;
  options: string;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  is_active: boolean;
  fields: CategoryField[];
}

export interface CategoryCreatePayload {
  name: string;
  slug?: string;
  description?: string;
  is_active?: boolean;
}

export interface CategoryUpdatePayload {
  name?: string;
  slug?: string;
  description?: string;
  is_active?: boolean;
}

export interface CategoryFieldCreatePayload {
  name: string;
  slug?: string;
  field_type?: string;
  is_required?: boolean;
  options?: string[];
}

/* ───────────────────────── Cart ────────────────────────── */

export interface CartItem {
  id: number;
  product_id: number;
  variant_id: number | null;
  quantity: number;
  product: Product;
  variant: ProductVariant | null;
}

export interface CartItemAddPayload {
  product_id: number;
  variant_id?: number;
  quantity: number;
}

/* ───────────────────────── Orders ──────────────────────── */

export interface Order {
  id: number;
  buyer_id: number;
  product_id: number;
  variant_id: number | null;
  address_id: number | null;
  quantity: number;
  unit_price: number;
  total_price: number;
  status: OrderStatus;
  note: string;
  created_at: string;
}

export interface CheckoutPayload {
  address_id?: number;
  note?: string;
}

export interface CheckoutResult {
  orders: Order[];
  total_amount: number;
  remaining_balance: number;
}

/* ───────────────────────── Reviews ─────────────────────── */

export interface Review {
  id: number;
  user_id: number;
  product_id: number;
  rating: number;
  text: string;
}

export interface ReviewCreatePayload {
  product_id: number;
  rating: number;
  text?: string;
}

/* ───────────────────────── Delivery ────────────────────── */

export interface Address {
  id: number;
  user_id: number;
  full_name: string;
  phone: string;
  country: string;
  city: string;
  street: string;
  postal_code: string;
  is_default: boolean;
}

export interface AddressCreatePayload {
  full_name: string;
  phone: string;
  country: string;
  city: string;
  street: string;
  postal_code: string;
  is_default?: boolean;
}

export interface DeliveryOption {
  code: string;
  name: string;
  estimated_days: number;
  price: string;
}

/* ───────────────────────── Notifications ───────────────── */

export interface Notification {
  id: number;
  user_id: number;
  message: string;
  is_read: boolean;
  created_at: string;
}

/* ───────────────────────── Main Page ───────────────────── */

export interface FilterResponse {
  min_price: number | null;
  max_price: number | null;
  categories: string[];
  brands: string[];
}

export interface ProductListResponse {
  items: Product[];
  page: number;
  page_size: number;
  total: number;
}

/* ───────────────────────── Chat: Seller ↔ Buyer ────────── */

export interface ChatSender {
  id: number;
  full_name: string;
  email: string;
}

export interface ChatMessage {
  id: number;
  conversation_id: number;
  sender_id: number;
  content: string;
  is_read: boolean;
  created_at: string;
  sender: ChatSender;
}

export interface ChatConversation {
  id: number;
  buyer_id: number;
  seller_id: number;
  product_id: number | null;
  created_at: string;
  buyer: ChatSender;
  seller: ChatSender;
  messages: ChatMessage[];
}

/* ───────────────────────── Chat: AI Assistant ───────────── */

export interface AIChatMessageOut {
  id: number;
  role: string;
  content: string;
  created_at: string;
}

export interface AIChatResponse {
  reply: string;
  history: AIChatMessageOut[];
}
