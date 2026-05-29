"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { PackageCheck } from "lucide-react";
import { ordersApi } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { formatDate, formatMoney, getErrorMessage } from "@/lib/format";

export default function OrdersPage() {
  const { isAuthenticated } = useAuth();
  const queryClient = useQueryClient();
  const ordersQuery = useQuery({
    queryKey: ["orders"],
    queryFn: ordersApi.list,
    enabled: isAuthenticated,
  });

  const cancelMutation = useMutation({
    mutationFn: ordersApi.cancel,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["orders"] });
      toast.success("Order cancelled");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  if (!isAuthenticated) {
    return (
      <div className="app-page">
        <section className="shop-state">
          <PackageCheck size={38} />
          <h2>Log in to view orders</h2>
        </section>
      </div>
    );
  }

  const orders = ordersQuery.data ?? [];

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Orders</h1>
            <p>Your purchase history from the API.</p>
          </div>
          <span className="status-pill">{orders.length} orders</span>
        </div>
      </section>

      <section className="app-list">
        {orders.map((order) => (
          <article className="app-row" key={order.id}>
            <div>
              <h3>Order #{order.id}</h3>
              <p>
                {order.status} - {formatMoney(order.total_price)} - {formatDate(order.created_at)}
              </p>
            </div>
            {order.status !== "Cancelled" && order.status !== "Delivered" && (
              <button className="app-button secondary" onClick={() => cancelMutation.mutate(order.id)} type="button">
                Cancel
              </button>
            )}
          </article>
        ))}
        {!ordersQuery.isLoading && orders.length === 0 && (
          <section className="shop-state compact">
            <PackageCheck size={38} />
            <h2>No orders</h2>
            <p>Checkout from cart to create orders.</p>
          </section>
        )}
      </section>
    </div>
  );
}
