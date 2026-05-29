"use client";

import { useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { Filter, PackageSearch, Search } from "lucide-react";
import { mainApi } from "@/lib/api";
import { ProductTile } from "@/components/catalog/ProductTile";

export default function SearchPage() {
  const searchParams = useSearchParams();
  const initialQuery = searchParams.get("query") ?? "";
  const marketId = searchParams.get("market_id");
  const [query, setQuery] = useState(initialQuery);
  const [submittedQuery, setSubmittedQuery] = useState(initialQuery);
  const [category, setCategory] = useState("");
  const [brand, setBrand] = useState("");
  const [sort, setSort] = useState("newest");

  const params = useMemo(
    () => ({
      query: submittedQuery || undefined,
      category: category || undefined,
      brand: brand || undefined,
      sort,
      market_id: marketId ? Number(marketId) : undefined,
      page: 1,
      page_size: 24,
    }),
    [brand, category, marketId, sort, submittedQuery]
  );

  const productsQuery = useQuery({
    queryKey: ["search-products", params],
    queryFn: () => mainApi.search(params),
  });

  const filtersQuery = useQuery({
    queryKey: ["main-filters"],
    queryFn: mainApi.filters,
  });

  const products = productsQuery.data?.items ?? [];

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Search</h1>
            <p>Find products from the live marketplace catalog.</p>
          </div>
          <span className="status-pill">{productsQuery.data?.total ?? products.length} results</span>
        </div>

        <form
          className="shop-hero-search"
          onSubmit={(event) => {
            event.preventDefault();
            setSubmittedQuery(query.trim());
          }}
        >
          <Search size={20} />
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search products" />
          <button type="submit">Search</button>
        </form>
      </section>

      <section className="shop-toolbar">
        <div className="shop-toolbar-title">
          <Filter size={20} />
          <div>
            <strong>Filters</strong>
            <span>{productsQuery.isFetching ? "Loading" : "Ready"}</span>
          </div>
        </div>
        <div className="shop-filter-row">
          <label>
            Category
            <select value={category} onChange={(event) => setCategory(event.target.value)}>
              <option value="">All categories</option>
              {(filtersQuery.data?.categories ?? []).map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
          <label>
            Brand
            <select value={brand} onChange={(event) => setBrand(event.target.value)}>
              <option value="">All brands</option>
              {(filtersQuery.data?.brands ?? []).map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
          <label>
            Sort
            <select value={sort} onChange={(event) => setSort(event.target.value)}>
              <option value="newest">Newest</option>
              <option value="price_asc">Price up</option>
              <option value="price_desc">Price down</option>
              <option value="name_asc">A-Z</option>
            </select>
          </label>
        </div>
      </section>

      {productsQuery.isError ? (
        <section className="shop-state">
          <PackageSearch size={38} />
          <h2>Products are unavailable</h2>
          <p>Start the API server and try again.</p>
        </section>
      ) : (
        <section className="app-grid">
          {products.map((product) => (
            <ProductTile key={product.id} product={product} />
          ))}
          {!productsQuery.isLoading && products.length === 0 && (
            <div className="shop-state shop-grid-empty">
              <PackageSearch size={38} />
              <h2>No products found</h2>
              <p>Change the query or filters.</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
