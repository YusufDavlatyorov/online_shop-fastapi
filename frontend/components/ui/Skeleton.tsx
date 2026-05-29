"use client";

import React from "react";

export function Skeleton({ className = "" }: { className?: string }) {
  return <div className={`skeleton ${className}`} />;
}

export function ProductCardSkeleton() {
  return (
    <div className="product-card">
      <Skeleton className="skeleton-image" />
      <div className="product-card-body">
        <Skeleton className="skeleton-text skeleton-text-sm" />
        <Skeleton className="skeleton-text skeleton-text-lg" />
        <Skeleton className="skeleton-text skeleton-text-md" />
      </div>
    </div>
  );
}

export function ProductGridSkeleton({ count = 8 }: { count?: number }) {
  return (
    <div className="product-grid">
      {Array.from({ length: count }).map((_, i) => (
        <ProductCardSkeleton key={i} />
      ))}
    </div>
  );
}
