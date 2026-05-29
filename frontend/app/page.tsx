"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowDownAZ,
  ArrowDownWideNarrow,
  ArrowUpWideNarrow,
  BadgeCheck,
  Boxes,
  Filter,
  PackageSearch,
  RotateCcw,
  Search,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  Star,
  Store,
  Truck,
} from "lucide-react";
import { mainApi, marketsApi, productsApi } from "@/lib/api";
import type { Product } from "@/lib/types";

const sortOptions = [
  { value: "newest", label: "Newest", icon: Sparkles },
  { value: "price_asc", label: "Price up", icon: ArrowUpWideNarrow },
  { value: "price_desc", label: "Price down", icon: ArrowDownWideNarrow },
  { value: "name_asc", label: "A-Z", icon: ArrowDownAZ },
] as const;

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

function productImage(product: Product) {
  return product.images?.find((image) => image.is_primary)?.image_url ?? product.images?.[0]?.image_url ?? "";
}

function ProductTile({ product }: { product: Product }) {
  const imageUrl = productImage(product);
  const discount =
    product.compare_at_price && product.compare_at_price > product.price
      ? Math.round((1 - Number(product.price) / Number(product.compare_at_price)) * 100)
      : 0;

  return (
    <Link className="shop-product-card" href={`/product/${product.id}`}>
      <div className="shop-product-media">
        {imageUrl ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={imageUrl} alt={product.name} loading="lazy" />
        ) : (
          <div className="shop-product-empty">
            <Boxes size={30} />
          </div>
        )}
        {discount > 0 && <span className="shop-product-discount">-{discount}%</span>}
        {product.is_featured && <span className="shop-product-featured">Featured</span>}
      </div>

      <div className="shop-product-content">
        <div className="shop-product-meta">
          <span>{product.category || "Catalog"}</span>
          <span className="shop-rating">
            <Star size={14} fill="currentColor" />
            {Number(product.average_rating || 0).toFixed(1)}
          </span>
        </div>
        <h3>{product.name}</h3>
        <p>{product.short_description || product.description || "Available from a trusted marketplace seller."}</p>
        <div className="shop-product-bottom">
          <div>
            <strong>{money.format(Number(product.price || 0))}</strong>
            {product.compare_at_price && product.compare_at_price > product.price && (
              <span>{money.format(Number(product.compare_at_price))}</span>
            )}
          </div>
          <small>{product.stock_count > 0 ? `${product.stock_count} in stock` : "Out of stock"}</small>
        </div>
      </div>
    </Link>
  );
}

function ProductSkeleton() {
  return (
    <div className="shop-product-card shop-skeleton-card">
      <div className="shop-skeleton shop-skeleton-media" />
      <div className="shop-product-content">
        <div className="shop-skeleton shop-skeleton-line short" />
        <div className="shop-skeleton shop-skeleton-line" />
        <div className="shop-skeleton shop-skeleton-line muted" />
      </div>
    </div>
  );
}

export default function Home() {
  const [query, setQuery] = useState("");
  const [submittedQuery, setSubmittedQuery] = useState("");
  const [category, setCategory] = useState("");
  const [brand, setBrand] = useState("");
  const [sort, setSort] = useState<(typeof sortOptions)[number]["value"]>("newest");

  const params = useMemo(
    () => ({
      query: submittedQuery || undefined,
      category: category || undefined,
      brand: brand || undefined,
      sort,
      page: 1,
      page_size: 12,
    }),
    [brand, category, sort, submittedQuery]
  );

  const productsQuery = useQuery({
    queryKey: ["main-products", params],
    queryFn: () => mainApi.products(params),
  });

  const filtersQuery = useQuery({
    queryKey: ["main-filters"],
    queryFn: mainApi.filters,
  });

  const marketsQuery = useQuery({
    queryKey: ["markets", "active"],
    queryFn: () => marketsApi.list(true),
  });

  const recommendationsQuery = useQuery({
    queryKey: ["product-recommendations"],
    queryFn: () => productsApi.recommendations(6),
  });

  const products = productsQuery.data?.items ?? [];
  const recommended = recommendationsQuery.data?.map((item) => item.product) ?? [];
  const categories = filtersQuery.data?.categories ?? [];
  const brands = filtersQuery.data?.brands ?? [];
  const markets = marketsQuery.data ?? [];
  const featured = products.find((product) => product.is_featured) ?? products[0] ?? recommended[0];
  const totalProducts = productsQuery.data?.total ?? products.length;
  const priceRange =
    filtersQuery.data?.min_price != null && filtersQuery.data?.max_price != null
      ? `${money.format(Number(filtersQuery.data.min_price))} - ${money.format(Number(filtersQuery.data.max_price))}`
      : "Live catalog";

  const submitSearch = (event: React.FormEvent) => {
    event.preventDefault();
    setSubmittedQuery(query.trim());
  };

  const clearFilters = () => {
    setQuery("");
    setSubmittedQuery("");
    setCategory("");
    setBrand("");
    setSort("newest");
  };

  return (
    <div className="shop-page">
      <section className="shop-hero" aria-labelledby="hero-title">
        <div className="shop-hero-copy">
          <span className="shop-kicker">
            <ShieldCheck size={16} />
            Verified marketplace
          </span>
          <h1 id="hero-title">Marketplace</h1>
          <p>
            Browse real products, compare stores, and find the right offer from the API-backed catalog.
          </p>

          <form className="shop-hero-search" onSubmit={submitSearch}>
            <Search size={20} />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search products, brands, categories"
              aria-label="Search products"
            />
            <button type="submit">Search</button>
          </form>

          <div className="shop-hero-stats">
            <div>
              <strong>{totalProducts}</strong>
              <span>products</span>
            </div>
            <div>
              <strong>{markets.length}</strong>
              <span>stores</span>
            </div>
            <div>
              <strong>{priceRange}</strong>
              <span>price range</span>
            </div>
          </div>
        </div>

        <div className="shop-hero-panel" aria-label="Featured product">
          {featured ? (
            <ProductTile product={featured} />
          ) : (
            <div className="shop-empty-panel">
              <PackageSearch size={42} />
              <h2>Catalog is ready</h2>
              <p>Products will appear here when the API returns catalog items.</p>
            </div>
          )}
        </div>
      </section>

      <section className="shop-toolbar" aria-label="Product filters">
        <div className="shop-toolbar-title">
          <SlidersHorizontal size={20} />
          <div>
            <strong>Catalog</strong>
            <span>{productsQuery.isFetching ? "Updating products" : `${totalProducts} results`}</span>
          </div>
        </div>

        <div className="shop-filter-row">
          <label>
            <Filter size={16} />
            <select value={category} onChange={(event) => setCategory(event.target.value)} aria-label="Category">
              <option value="">All categories</option>
              {categories.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <label>
            <BadgeCheck size={16} />
            <select value={brand} onChange={(event) => setBrand(event.target.value)} aria-label="Brand">
              <option value="">All brands</option>
              {brands.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <div className="shop-sort-tabs" role="group" aria-label="Sort products">
            {sortOptions.map((option) => {
              const Icon = option.icon;
              return (
                <button
                  key={option.value}
                  type="button"
                  className={sort === option.value ? "active" : ""}
                  onClick={() => setSort(option.value)}
                  title={option.label}
                >
                  <Icon size={16} />
                  <span>{option.label}</span>
                </button>
              );
            })}
          </div>

          <button className="shop-reset-btn" type="button" onClick={clearFilters} title="Reset filters">
            <RotateCcw size={16} />
            Reset
          </button>
        </div>
      </section>

      {productsQuery.isError ? (
        <section className="shop-state">
          <PackageSearch size={38} />
          <h2>Could not load products</h2>
          <p>Check that the FastAPI server is running on the configured API URL.</p>
        </section>
      ) : (
        <section className="shop-grid" aria-label="Products">
          {productsQuery.isLoading
            ? Array.from({ length: 8 }).map((_, index) => <ProductSkeleton key={index} />)
            : products.map((product) => <ProductTile key={product.id} product={product} />)}
          {!productsQuery.isLoading && products.length === 0 && (
            <div className="shop-state shop-grid-empty">
              <PackageSearch size={38} />
              <h2>No products found</h2>
              <p>Try a different search term or clear filters.</p>
            </div>
          )}
        </section>
      )}

      <section className="shop-section">
        <div className="shop-section-heading">
          <div>
            <span className="shop-kicker">
              <Sparkles size={16} />
              Recommended
            </span>
            <h2>Picked from your catalog</h2>
          </div>
        </div>
        <div className="shop-compact-grid">
          {(recommended.length ? recommended : products.slice(0, 6)).map((product) => (
            <ProductTile key={`recommended-${product.id}`} product={product} />
          ))}
        </div>
      </section>

      <section className="shop-section shop-market-section" id="markets">
        <div className="shop-section-heading">
          <div>
            <span className="shop-kicker">
              <Store size={16} />
              Stores
            </span>
            <h2>Active sellers</h2>
          </div>
          <span className="shop-section-note">{markets.length} stores online</span>
        </div>

        <div className="shop-market-grid">
          {markets.slice(0, 6).map((market) => (
            <Link className="shop-market-card" href={`/search?market_id=${market.id}`} key={market.id}>
              <div className="shop-market-logo">
                {market.logo_url ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={market.logo_url} alt={market.name} loading="lazy" />
                ) : (
                  <Store size={24} />
                )}
              </div>
              <div>
                <h3>{market.name}</h3>
                <p>{market.short_description || market.city || "Marketplace seller"}</p>
                <span>
                  <Star size={14} fill="currentColor" />
                  {Number(market.average_rating || 0).toFixed(1)}
                </span>
              </div>
            </Link>
          ))}
          {!marketsQuery.isLoading && markets.length === 0 && (
            <div className="shop-state shop-grid-empty">
              <Store size={38} />
              <h2>No active stores yet</h2>
              <p>Markets will appear here when the API returns active sellers.</p>
            </div>
          )}
        </div>
      </section>

      <section className="shop-benefits" aria-label="Marketplace benefits">
        <div>
          <Truck size={22} />
          <strong>Delivery options</strong>
          <span>Ready for checkout flows from your API.</span>
        </div>
        <div>
          <ShieldCheck size={22} />
          <strong>Protected accounts</strong>
          <span>Auth, roles, carts and orders stay on the backend.</span>
        </div>
        <div>
          <BadgeCheck size={22} />
          <strong>Verified sellers</strong>
          <span>Store status and ratings come from marketplace data.</span>
        </div>
      </section>
    </div>
  );
}
