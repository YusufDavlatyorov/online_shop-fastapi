"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { MapPin, Store } from "lucide-react";
import { marketsApi } from "@/lib/api";

export default function MarketPage() {
  const marketsQuery = useQuery({
    queryKey: ["markets", "page"],
    queryFn: () => marketsApi.list(true),
  });

  const markets = marketsQuery.data ?? [];

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Markets</h1>
            <p>Active sellers from your marketplace API.</p>
          </div>
          <span className="status-pill">{markets.length} active</span>
        </div>
      </section>

      {marketsQuery.isError ? (
        <section className="shop-state">
          <Store size={38} />
          <h2>Markets are unavailable</h2>
          <p>Start the API server and try again.</p>
        </section>
      ) : (
        <section className="app-grid three">
          {markets.map((market) => (
            <Link className="app-card" href={`/search?market_id=${market.id}`} key={market.id}>
              <div className="shop-market-logo">
                {market.logo_url ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={market.logo_url} alt={market.name} loading="lazy" />
                ) : (
                  <Store size={24} />
                )}
              </div>
              <h3>{market.name}</h3>
              <p>{market.short_description || market.description || "Seller"}</p>
              {(market.city || market.country) && (
                <p>
                  <MapPin size={14} /> {[market.city, market.country].filter(Boolean).join(", ")}
                </p>
              )}
            </Link>
          ))}
          {!marketsQuery.isLoading && markets.length === 0 && (
            <div className="shop-state shop-grid-empty compact">
              <Store size={38} />
              <h2>No active markets</h2>
              <p>Create a market with a seller account.</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
