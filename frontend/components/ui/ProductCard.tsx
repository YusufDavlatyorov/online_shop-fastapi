"use client";

import React from "react";
import Image from "next/image";
import Link from "next/link";
import { Star, ShoppingCart } from "lucide-react";
import type { Product } from "@/lib/types";

interface ProductCardProps {
  product: Product;
}

export function ProductCard({ product }: ProductCardProps) {
  const primaryImage = product.images?.find((img) => img.is_primary) ?? product.images?.[0];
  const imageUrl = primaryImage?.image_url || "/placeholder-product.svg";
  const hasDiscount = product.compare_at_price && product.compare_at_price > product.price;
  const discountPercent = hasDiscount
    ? Math.round((1 - Number(product.price) / Number(product.compare_at_price)) * 100)
    : 0;

  return (
    <Link href={`/product/${product.id}`} className="product-card" id={`product-card-${product.id}`}>
      <div className="product-card-image">
        {imageUrl.startsWith("http") ? (
          <Image
            src={imageUrl}
            alt={product.name}
            fill
            sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 25vw"
            className="product-card-img"
          />
        ) : (
          <div className="product-card-placeholder">
            <ShoppingCart size={40} />
          </div>
        )}
        {hasDiscount && (
          <span className="product-discount-badge">-{discountPercent}%</span>
        )}
        {product.is_featured && (
          <span className="product-featured-badge">Featured</span>
        )}
      </div>
      <div className="product-card-body">
        <p className="product-card-category">{product.category || "Uncategorized"}</p>
        <h3 className="product-card-name">{product.name}</h3>
        <div className="product-card-rating">
          <Star size={14} fill="currentColor" />
          <span>{product.average_rating.toFixed(1)}</span>
          <span className="product-card-reviews">({product.total_reviews})</span>
        </div>
        <div className="product-card-price">
          <span className="price-current">${Number(product.price).toFixed(2)}</span>
          {hasDiscount && (
            <span className="price-compare">
              ${Number(product.compare_at_price).toFixed(2)}
            </span>
          )}
        </div>
      </div>
    </Link>
  );
}
