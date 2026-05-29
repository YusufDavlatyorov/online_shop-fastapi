"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { Boxes, MessageSquare, ShoppingCart, Star, Trash2 } from "lucide-react";
import { productsApi, reviewsApi } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { useCart } from "@/lib/hooks/useCart";
import { formatMoney, getErrorMessage } from "@/lib/format";
import { ProductTile } from "@/components/catalog/ProductTile";

export default function ProductPage() {
  const params = useParams<{ id: string }>();
  const productId = Number(params.id);
  const router = useRouter();
  const queryClient = useQueryClient();
  const { isAuthenticated } = useAuth();
  const { addToCart, isAdding } = useCart();
  const [quantity, setQuantity] = useState(1);
  const [rating, setRating] = useState(5);
  const [text, setText] = useState("");

  const productQuery = useQuery({
    queryKey: ["product", productId],
    queryFn: () => productsApi.get(productId),
    enabled: Number.isFinite(productId),
  });

  const reviewsQuery = useQuery({
    queryKey: ["reviews", productId],
    queryFn: () => reviewsApi.listByProduct(productId),
    enabled: Number.isFinite(productId),
  });

  const similarQuery = useQuery({
    queryKey: ["similar", productId],
    queryFn: () => productsApi.similar(productId, 4),
    enabled: Number.isFinite(productId),
  });

  const reviewMutation = useMutation({
    mutationFn: () => reviewsApi.create({ product_id: productId, rating, text }),
    onSuccess: () => {
      setText("");
      queryClient.invalidateQueries({ queryKey: ["reviews", productId] });
      toast.success("Review saved");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const deleteReviewMutation = useMutation({
    mutationFn: reviewsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["reviews", productId] });
      toast.success("Review deleted");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const product = productQuery.data;
  const imageUrl = product?.images?.find((image) => image.is_primary)?.image_url ?? product?.images?.[0]?.image_url;

  if (productQuery.isError) {
    return (
      <div className="app-page">
        <section className="shop-state">
          <Boxes size={38} />
          <h2>Product not found</h2>
          <p>The API did not return this product.</p>
        </section>
      </div>
    );
  }

  return (
    <div className="app-page app-shell">
      {product && (
        <section className="product-detail">
          <div className="product-detail-media">
            {imageUrl ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={imageUrl} alt={product.name} />
            ) : (
              <div className="shop-product-empty">
                <Boxes size={46} />
              </div>
            )}
          </div>
          <div className="product-detail-info app-panel">
            <span className="shop-kicker">{product.category || "Product"}</span>
            <h1>{product.name}</h1>
            <div className="price-line">
              <strong>{formatMoney(product.price)}</strong>
              {product.compare_at_price && product.compare_at_price > product.price && (
                <span>{formatMoney(product.compare_at_price)}</span>
              )}
            </div>
            <p className="app-muted">{product.description || product.short_description}</p>
            <span className="status-pill">
              <Star size={14} fill="currentColor" />
              {Number(product.average_rating || 0).toFixed(1)} rating
            </span>
            <label className="app-muted">
              Quantity
              <input
                className="app-input"
                type="number"
                min={1}
                max={999}
                value={quantity}
                onChange={(event) => setQuantity(Number(event.target.value))}
              />
            </label>
            <button
              className="app-button"
              disabled={isAdding || product.stock_count < 1}
              onClick={() => {
                if (!isAuthenticated) {
                  router.push("/login");
                  return;
                }
                addToCart({ product_id: product.id, quantity });
              }}
              type="button"
            >
              <ShoppingCart size={18} />
              Add to cart
            </button>
          </div>
        </section>
      )}

      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h2>Reviews</h2>
            <p>Feedback from buyers.</p>
          </div>
        </div>
        <div className="app-list">
          {(reviewsQuery.data ?? []).map((review) => (
            <article className="app-row" key={review.id}>
              <div>
                <h3>{review.rating}/5</h3>
                <p>{review.text || "No text"}</p>
              </div>
              {isAuthenticated && (
                <button className="app-button danger" onClick={() => deleteReviewMutation.mutate(review.id)} type="button">
                  <Trash2 size={16} />
                  Delete
                </button>
              )}
            </article>
          ))}
          {!reviewsQuery.isLoading && (reviewsQuery.data ?? []).length === 0 && <p className="app-muted">No reviews.</p>}
        </div>

        {isAuthenticated && (
          <form
            className="app-form wide"
            onSubmit={(event) => {
              event.preventDefault();
              reviewMutation.mutate();
            }}
          >
            <label>
              Rating
              <select value={rating} onChange={(event) => setRating(Number(event.target.value))}>
                {[5, 4, 3, 2, 1].map((value) => (
                  <option key={value} value={value}>
                    {value}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Review
              <textarea value={text} onChange={(event) => setText(event.target.value)} />
            </label>
            <button className="app-button" disabled={reviewMutation.isPending} type="submit">
              <MessageSquare size={18} />
              Send review
            </button>
          </form>
        )}
      </section>

      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h2>Similar products</h2>
          </div>
        </div>
        <div className="app-grid">
          {(similarQuery.data ?? []).map((item) => (
            <ProductTile key={item.product.id} product={item.product} />
          ))}
        </div>
      </section>
    </div>
  );
}
