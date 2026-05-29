"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { ImagePlus, PackagePlus, Store, Trash2 } from "lucide-react";
import { categoriesApi, marketsApi, ordersApi, productsApi } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { formatMoney, getErrorMessage } from "@/lib/format";
import type { Category, Market, OrderStatus, Product, ProductVariant } from "@/lib/types";

const statuses: OrderStatus[] = ["Pending", "Paid", "Processing", "Shipped", "Delivered", "Cancelled"] as OrderStatus[];

export default function SellerPage() {
  const { isAuthenticated, isSeller, isAdmin } = useAuth();
  const queryClient = useQueryClient();
  const [marketName, setMarketName] = useState("");
  const [marketDescription, setMarketDescription] = useState("");
  const [product, setProduct] = useState({
    name: "",
    description: "",
    price: 1,
    stock_count: 1,
    category: "",
    brand: "",
    market_id: 0,
  });

  const marketsQuery = useQuery({
    queryKey: ["my-markets"],
    queryFn: marketsApi.mine,
    enabled: isAuthenticated && isSeller,
  });

  const markets = marketsQuery.data ?? [];
  const productsQuery = useQuery({
    queryKey: ["seller-products", markets.map((market) => market.id).join(",")],
    queryFn: async () => {
      const lists = await Promise.all(markets.map((market) => productsApi.list({ market_id: market.id, active_only: false })));
      return lists.flat();
    },
    enabled: isAuthenticated && isSeller && markets.length > 0,
  });

  const sellerOrdersQuery = useQuery({
    queryKey: ["seller-orders"],
    queryFn: () => ordersApi.sellerOrders(),
    enabled: isAuthenticated && isSeller,
  });

  const categoriesQuery = useQuery({
    queryKey: ["admin-categories"],
    queryFn: () => categoriesApi.list(true),
    enabled: isAuthenticated && isAdmin,
  });

  const createMarketMutation = useMutation({
    mutationFn: () => marketsApi.create({ name: marketName, description: marketDescription }),
    onSuccess: () => {
      setMarketName("");
      setMarketDescription("");
      queryClient.invalidateQueries({ queryKey: ["my-markets"] });
      toast.success("Market created");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const createProductMutation = useMutation({
    mutationFn: () => productsApi.create(product),
    onSuccess: () => {
      setProduct({ name: "", description: "", price: 1, stock_count: 1, category: "", brand: "", market_id: 0 });
      queryClient.invalidateQueries({ queryKey: ["seller-products"] });
      toast.success("Product created");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const updateOrderMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: OrderStatus }) => ordersApi.sellerUpdateStatus(id, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["seller-orders"] });
      toast.success("Order status updated");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  if (!isAuthenticated || !isSeller) {
    return (
      <div className="app-page">
        <section className="shop-state">
          <Store size={38} />
          <h2>Seller account required</h2>
          <p>Log in as seller or admin.</p>
        </section>
      </div>
    );
  }

  const products = productsQuery.data ?? [];
  const orders = sellerOrdersQuery.data ?? [];

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Seller</h1>
            <p>Manage all create, update and delete API actions.</p>
          </div>
          <span className="status-pill">{markets.length} markets</span>
        </div>
      </section>

      <section className="app-grid two">
        <form
          className="app-form wide"
          onSubmit={(event) => {
            event.preventDefault();
            createMarketMutation.mutate();
          }}
        >
          <h2>Create market</h2>
          <label>
            Name
            <input value={marketName} onChange={(event) => setMarketName(event.target.value)} required />
          </label>
          <label>
            Description
            <textarea value={marketDescription} onChange={(event) => setMarketDescription(event.target.value)} />
          </label>
          <button className="app-button" disabled={createMarketMutation.isPending} type="submit">
            <Store size={18} />
            Create market
          </button>
        </form>

        <form
          className="app-form wide"
          onSubmit={(event) => {
            event.preventDefault();
            createProductMutation.mutate();
          }}
        >
          <h2>Create product</h2>
          <label>
            Market
            <select
              value={product.market_id || ""}
              onChange={(event) => setProduct({ ...product, market_id: Number(event.target.value) })}
              required
            >
              <option value="">Select market</option>
              {markets.map((market) => (
                <option key={market.id} value={market.id}>
                  {market.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Product name
            <input value={product.name} onChange={(event) => setProduct({ ...product, name: event.target.value })} required />
          </label>
          <label>
            Description
            <textarea value={product.description} onChange={(event) => setProduct({ ...product, description: event.target.value })} />
          </label>
          <label>
            Price
            <input type="number" min={0.01} step="0.01" value={product.price} onChange={(event) => setProduct({ ...product, price: Number(event.target.value) })} required />
          </label>
          <label>
            Stock
            <input type="number" min={0} value={product.stock_count} onChange={(event) => setProduct({ ...product, stock_count: Number(event.target.value) })} required />
          </label>
          <label>
            Category
            <input value={product.category} onChange={(event) => setProduct({ ...product, category: event.target.value })} />
          </label>
          <label>
            Brand
            <input value={product.brand} onChange={(event) => setProduct({ ...product, brand: event.target.value })} />
          </label>
          <button className="app-button" disabled={createProductMutation.isPending || markets.length === 0} type="submit">
            <PackagePlus size={18} />
            Create product
          </button>
        </form>
      </section>

      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h2>Markets</h2>
            <p>PATCH and DELETE /markets.</p>
          </div>
        </div>
        <div className="app-list">
          {markets.map((market) => (
            <MarketEditor key={market.id} market={market} />
          ))}
        </div>
      </section>

      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h2>Products</h2>
            <p>PATCH and DELETE /products, plus images and variants.</p>
          </div>
        </div>
        <div className="app-list">
          {products.map((item) => (
            <ProductEditor key={item.id} product={item} />
          ))}
          {!productsQuery.isLoading && products.length === 0 && <p className="app-muted">No products for your markets.</p>}
        </div>
      </section>

      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h2>Seller orders</h2>
            <p>PATCH /seller/orders/:id/status.</p>
          </div>
        </div>
        <div className="app-list">
          {orders.map((order) => (
            <article className="app-row" key={order.id}>
              <div>
                <h3>Order #{order.id}</h3>
                <p>{order.status} - {formatMoney(order.total_price)}</p>
              </div>
              <select
                className="app-input"
                value={order.status}
                onChange={(event) => updateOrderMutation.mutate({ id: order.id, status: event.target.value as OrderStatus })}
              >
                {statuses.map((status) => (
                  <option key={status} value={status}>
                    {status}
                  </option>
                ))}
              </select>
            </article>
          ))}
          {!sellerOrdersQuery.isLoading && orders.length === 0 && <p className="app-muted">No seller orders.</p>}
        </div>
      </section>

      {isAdmin && <CategoryAdmin categories={categoriesQuery.data ?? []} />}
    </div>
  );
}

function MarketEditor({ market }: { market: Market }) {
  const queryClient = useQueryClient();
  const [draft, setDraft] = useState({
    name: market.name,
    description: market.description,
    short_description: market.short_description,
    city: market.city,
    country: market.country,
    is_active: market.is_active,
  });

  const updateMutation = useMutation({
    mutationFn: () => marketsApi.update(market.id, draft),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["my-markets"] });
      toast.success("Market updated");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const deleteMutation = useMutation({
    mutationFn: () => marketsApi.delete(market.id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["my-markets"] });
      toast.success("Market deleted");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  return (
    <form
      className="app-form wide"
      onSubmit={(event) => {
        event.preventDefault();
        updateMutation.mutate();
      }}
    >
      <h3>{market.name}</h3>
      <label>Name<input value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} /></label>
      <label>Short description<input value={draft.short_description} onChange={(event) => setDraft({ ...draft, short_description: event.target.value })} /></label>
      <label>Description<textarea value={draft.description} onChange={(event) => setDraft({ ...draft, description: event.target.value })} /></label>
      <label>City<input value={draft.city} onChange={(event) => setDraft({ ...draft, city: event.target.value })} /></label>
      <label>Country<input value={draft.country} onChange={(event) => setDraft({ ...draft, country: event.target.value })} /></label>
      <label><input type="checkbox" checked={draft.is_active} onChange={(event) => setDraft({ ...draft, is_active: event.target.checked })} /> Active</label>
      <div className="app-actions">
        <button className="app-button" disabled={updateMutation.isPending} type="submit">Update market</button>
        <button className="app-button danger" disabled={deleteMutation.isPending} onClick={() => deleteMutation.mutate()} type="button">
          <Trash2 size={16} />
          Delete
        </button>
      </div>
    </form>
  );
}

function ProductEditor({ product }: { product: Product }) {
  const queryClient = useQueryClient();
  const [draft, setDraft] = useState({
    name: product.name,
    description: product.description,
    price: Number(product.price),
    stock_count: product.stock_count,
    category: product.category,
    brand: product.brand,
    is_active: product.is_active,
    is_featured: product.is_featured,
  });
  const [imageUrl, setImageUrl] = useState("");
  const [variant, setVariant] = useState({ sku: "", title: "", stock_count: 0, price_delta: 0 });

  const refresh = () => {
    queryClient.invalidateQueries({ queryKey: ["seller-products"] });
    queryClient.invalidateQueries({ queryKey: ["product", product.id] });
  };

  const updateMutation = useMutation({
    mutationFn: () => productsApi.update(product.id, draft),
    onSuccess: () => {
      refresh();
      toast.success("Product updated");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const deleteMutation = useMutation({
    mutationFn: () => productsApi.delete(product.id),
    onSuccess: () => {
      refresh();
      toast.success("Product deleted");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const imageMutation = useMutation({
    mutationFn: () => productsApi.addImage(product.id, { image_url: imageUrl, is_primary: product.images.length === 0 }),
    onSuccess: () => {
      setImageUrl("");
      refresh();
      toast.success("Image added");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const deleteImageMutation = useMutation({
    mutationFn: (imageId: number) => productsApi.deleteImage(product.id, imageId),
    onSuccess: () => {
      refresh();
      toast.success("Image deleted");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const variantMutation = useMutation({
    mutationFn: () => productsApi.addVariant(product.id, { ...variant, is_active: true }),
    onSuccess: () => {
      setVariant({ sku: "", title: "", stock_count: 0, price_delta: 0 });
      refresh();
      toast.success("Variant added");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const deleteVariantMutation = useMutation({
    mutationFn: (variantId: number) => productsApi.deleteVariant(product.id, variantId),
    onSuccess: () => {
      refresh();
      toast.success("Variant deleted");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  return (
    <form
      className="app-form wide"
      onSubmit={(event) => {
        event.preventDefault();
        updateMutation.mutate();
      }}
    >
      <h3>{product.name}</h3>
      <label>Name<input value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} /></label>
      <label>Description<textarea value={draft.description} onChange={(event) => setDraft({ ...draft, description: event.target.value })} /></label>
      <label>Price<input type="number" min={0.01} step="0.01" value={draft.price} onChange={(event) => setDraft({ ...draft, price: Number(event.target.value) })} /></label>
      <label>Stock<input type="number" min={0} value={draft.stock_count} onChange={(event) => setDraft({ ...draft, stock_count: Number(event.target.value) })} /></label>
      <label>Category<input value={draft.category} onChange={(event) => setDraft({ ...draft, category: event.target.value })} /></label>
      <label>Brand<input value={draft.brand} onChange={(event) => setDraft({ ...draft, brand: event.target.value })} /></label>
      <label><input type="checkbox" checked={draft.is_active} onChange={(event) => setDraft({ ...draft, is_active: event.target.checked })} /> Active</label>
      <label><input type="checkbox" checked={draft.is_featured} onChange={(event) => setDraft({ ...draft, is_featured: event.target.checked })} /> Featured</label>
      <div className="app-actions">
        <button className="app-button" disabled={updateMutation.isPending} type="submit">Update product</button>
        <button className="app-button danger" disabled={deleteMutation.isPending} onClick={() => deleteMutation.mutate()} type="button">
          <Trash2 size={16} />
          Delete
        </button>
      </div>

      <h3>Images</h3>
      <div className="app-actions">
        <input className="app-input" value={imageUrl} onChange={(event) => setImageUrl(event.target.value)} placeholder="Image URL" />
        <button className="app-button secondary" disabled={!imageUrl || imageMutation.isPending} onClick={() => imageMutation.mutate()} type="button">
          <ImagePlus size={16} />
          Add image
        </button>
      </div>
      {product.images.map((image) => (
        <article className="app-row" key={image.id}>
          <p>{image.image_url}</p>
          <button className="app-button danger" onClick={() => deleteImageMutation.mutate(image.id)} type="button">Delete</button>
        </article>
      ))}

      <h3>Variants</h3>
      <div className="app-grid two">
        <input className="app-input" value={variant.sku} onChange={(event) => setVariant({ ...variant, sku: event.target.value })} placeholder="SKU" />
        <input className="app-input" value={variant.title} onChange={(event) => setVariant({ ...variant, title: event.target.value })} placeholder="Title" />
        <input className="app-input" type="number" min={0} value={variant.stock_count} onChange={(event) => setVariant({ ...variant, stock_count: Number(event.target.value) })} placeholder="Stock" />
        <input className="app-input" type="number" step="0.01" value={variant.price_delta} onChange={(event) => setVariant({ ...variant, price_delta: Number(event.target.value) })} placeholder="Price delta" />
      </div>
      <button className="app-button secondary" disabled={!variant.sku || !variant.title || variantMutation.isPending} onClick={() => variantMutation.mutate()} type="button">
        Add variant
      </button>
      {product.variants.map((item) => (
        <VariantEditor key={item.id} productId={product.id} variant={item} onDelete={() => deleteVariantMutation.mutate(item.id)} />
      ))}
    </form>
  );
}

function VariantEditor({ productId, variant, onDelete }: { productId: number; variant: ProductVariant; onDelete: () => void }) {
  const queryClient = useQueryClient();
  const [draft, setDraft] = useState({
    title: variant.title,
    stock_count: variant.stock_count,
    price_delta: Number(variant.price_delta),
    is_active: variant.is_active,
  });

  const updateMutation = useMutation({
    mutationFn: () => productsApi.updateVariant(productId, variant.id, draft),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["seller-products"] });
      queryClient.invalidateQueries({ queryKey: ["product", productId] });
      toast.success("Variant updated");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  return (
    <article className="app-row">
      <div>
        <h3>{variant.sku}</h3>
        <input className="app-input" value={draft.title} onChange={(event) => setDraft({ ...draft, title: event.target.value })} />
      </div>
      <div className="app-actions">
        <input className="app-input" type="number" min={0} value={draft.stock_count} onChange={(event) => setDraft({ ...draft, stock_count: Number(event.target.value) })} />
        <button className="app-button secondary" onClick={() => updateMutation.mutate()} type="button">Update</button>
        <button className="app-button danger" onClick={onDelete} type="button">Delete</button>
      </div>
    </article>
  );
}

function CategoryAdmin({ categories }: { categories: Category[] }) {
  const queryClient = useQueryClient();
  const [category, setCategory] = useState({ name: "", slug: "", description: "", is_active: true });
  const [field, setField] = useState({ category_id: 0, name: "", slug: "", field_type: "text", is_required: false, options: "" });

  const createMutation = useMutation({
    mutationFn: () => categoriesApi.create(category),
    onSuccess: () => {
      setCategory({ name: "", slug: "", description: "", is_active: true });
      queryClient.invalidateQueries({ queryKey: ["admin-categories"] });
      toast.success("Category created");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const fieldMutation = useMutation({
    mutationFn: () =>
      categoriesApi.createField(field.category_id, {
        name: field.name,
        slug: field.slug || undefined,
        field_type: field.field_type,
        is_required: field.is_required,
        options: field.options.split(",").map((item) => item.trim()).filter(Boolean),
      }),
    onSuccess: () => {
      setField({ category_id: 0, name: "", slug: "", field_type: "text", is_required: false, options: "" });
      queryClient.invalidateQueries({ queryKey: ["admin-categories"] });
      toast.success("Category field created");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  return (
    <section className="app-panel">
      <div className="app-heading">
        <div>
          <h2>Admin categories</h2>
          <p>POST, PATCH and DELETE /categories.</p>
        </div>
      </div>

      <form className="app-form wide" onSubmit={(event) => { event.preventDefault(); createMutation.mutate(); }}>
        <h3>Create category</h3>
        <label>Name<input value={category.name} onChange={(event) => setCategory({ ...category, name: event.target.value })} required /></label>
        <label>Slug<input value={category.slug} onChange={(event) => setCategory({ ...category, slug: event.target.value })} /></label>
        <label>Description<textarea value={category.description} onChange={(event) => setCategory({ ...category, description: event.target.value })} /></label>
        <label><input type="checkbox" checked={category.is_active} onChange={(event) => setCategory({ ...category, is_active: event.target.checked })} /> Active</label>
        <button className="app-button" type="submit">Create category</button>
      </form>

      <form className="app-form wide" onSubmit={(event) => { event.preventDefault(); fieldMutation.mutate(); }}>
        <h3>Create category field</h3>
        <label>Category<select value={field.category_id || ""} onChange={(event) => setField({ ...field, category_id: Number(event.target.value) })} required>
          <option value="">Select category</option>
          {categories.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
        </select></label>
        <label>Name<input value={field.name} onChange={(event) => setField({ ...field, name: event.target.value })} required /></label>
        <label>Slug<input value={field.slug} onChange={(event) => setField({ ...field, slug: event.target.value })} /></label>
        <label>Type<input value={field.field_type} onChange={(event) => setField({ ...field, field_type: event.target.value })} /></label>
        <label>Options<input value={field.options} onChange={(event) => setField({ ...field, options: event.target.value })} placeholder="a,b,c" /></label>
        <label><input type="checkbox" checked={field.is_required} onChange={(event) => setField({ ...field, is_required: event.target.checked })} /> Required</label>
        <button className="app-button" disabled={!field.category_id} type="submit">Create field</button>
      </form>

      <div className="app-list">
        {categories.map((item) => (
          <CategoryEditor key={item.id} category={item} />
        ))}
      </div>
    </section>
  );
}

function CategoryEditor({ category }: { category: Category }) {
  const queryClient = useQueryClient();
  const [draft, setDraft] = useState({
    name: category.name,
    slug: category.slug,
    description: category.description,
    is_active: category.is_active,
  });

  const updateMutation = useMutation({
    mutationFn: () => categoriesApi.update(category.id, draft),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-categories"] });
      toast.success("Category updated");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const deleteMutation = useMutation({
    mutationFn: () => categoriesApi.delete(category.id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-categories"] });
      toast.success("Category deleted");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  return (
    <form className="app-form wide" onSubmit={(event) => { event.preventDefault(); updateMutation.mutate(); }}>
      <h3>{category.name}</h3>
      <label>Name<input value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} /></label>
      <label>Slug<input value={draft.slug} onChange={(event) => setDraft({ ...draft, slug: event.target.value })} /></label>
      <label>Description<textarea value={draft.description} onChange={(event) => setDraft({ ...draft, description: event.target.value })} /></label>
      <label><input type="checkbox" checked={draft.is_active} onChange={(event) => setDraft({ ...draft, is_active: event.target.checked })} /> Active</label>
      <div className="app-actions">
        <button className="app-button" type="submit">Update category</button>
        <button className="app-button danger" onClick={() => deleteMutation.mutate()} type="button">Delete</button>
      </div>
    </form>
  );
}
