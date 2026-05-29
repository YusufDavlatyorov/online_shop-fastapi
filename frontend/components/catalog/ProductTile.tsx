"use client";

import Link from "next/link";
import { Boxes, Star } from "lucide-react";
import type { Product } from "@/lib/types";
import { formatMoney } from "@/lib/format";

function productImage(product: Product) {
  return product.images?.find((image) => image.is_primary)?.image_url ?? product.images?.[0]?.image_url ?? "";
}

export function ProductTile({ product }: { product: Product }) {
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
        <p>{product.short_description || product.description || "Product from marketplace catalog."}</p>
        <div className="shop-product-bottom">
          <div>
            <strong>{formatMoney(product.price)}</strong>
            {product.compare_at_price && product.compare_at_price > product.price && (
              <span>{formatMoney(product.compare_at_price)}</span>
            )}
          </div>
          <small>{product.stock_count > 0 ? `${product.stock_count} in stock` : "Out of stock"}</small>
        </div>
      </div>
    </Link>
  );
}
