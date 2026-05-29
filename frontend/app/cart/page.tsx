"use client";

import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { ShoppingCart, Trash2 } from "lucide-react";
import { deliveryApi, ordersApi } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { useCart } from "@/lib/hooks/useCart";
import { formatMoney, getErrorMessage } from "@/lib/format";

export default function CartPage() {
  const { isAuthenticated } = useAuth();
  const { items, totalPrice, isLoading, updateQuantity, removeFromCart, clearCart } = useCart();
  const [addressId, setAddressId] = useState("");
  const [note, setNote] = useState("");

  const addressesQuery = useQuery({
    queryKey: ["addresses"],
    queryFn: deliveryApi.addresses,
    enabled: isAuthenticated,
  });

  const checkoutMutation = useMutation({
    mutationFn: () => ordersApi.checkout({ address_id: addressId ? Number(addressId) : undefined, note }),
    onSuccess: () => {
      toast.success("Order created");
      clearCart();
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  if (!isAuthenticated) {
    return (
      <div className="app-page">
        <section className="shop-state">
          <ShoppingCart size={38} />
          <h2>Log in to view cart</h2>
          <p>Your cart is connected to your account.</p>
        </section>
      </div>
    );
  }

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Cart</h1>
            <p>{items.length} items in your cart.</p>
          </div>
          <span className="status-pill">{formatMoney(totalPrice)}</span>
        </div>
      </section>

      <section className="app-list">
        {items.map((item) => (
          <article className="app-row" key={item.id}>
            <div>
              <h3>{item.product.name}</h3>
              <p>{formatMoney(item.product.price)} x {item.quantity}</p>
            </div>
            <div className="app-actions">
              <input
                className="app-input"
                style={{ width: 90 }}
                type="number"
                min={1}
                max={999}
                value={item.quantity}
                onChange={(event) => updateQuantity({ itemId: item.id, quantity: Number(event.target.value) })}
              />
              <button className="app-button danger" onClick={() => removeFromCart(item.id)} type="button">
                <Trash2 size={16} />
              </button>
            </div>
          </article>
        ))}
        {!isLoading && items.length === 0 && (
          <section className="shop-state compact">
            <ShoppingCart size={38} />
            <h2>Cart is empty</h2>
            <p>Add products from the catalog.</p>
          </section>
        )}
      </section>

      {items.length > 0 && (
        <form
          className="app-form wide"
          onSubmit={(event) => {
            event.preventDefault();
            checkoutMutation.mutate();
          }}
        >
          <label>
            Address
            <select value={addressId} onChange={(event) => setAddressId(event.target.value)}>
              <option value="">No address</option>
              {(addressesQuery.data ?? []).map((address) => (
                <option key={address.id} value={address.id}>
                  {address.city}, {address.street}
                </option>
              ))}
            </select>
          </label>
          <label>
            Note
            <textarea value={note} onChange={(event) => setNote(event.target.value)} />
          </label>
          <button className="app-button" disabled={checkoutMutation.isPending} type="submit">
            Checkout
          </button>
        </form>
      )}
    </div>
  );
}
