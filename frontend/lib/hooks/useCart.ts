"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { cartApi } from "../api";
import type { CartItemAddPayload } from "../types";
import toast from "react-hot-toast";
import { useAuth } from "./useAuth";

export function useCart() {
  const queryClient = useQueryClient();
  const { isAuthenticated } = useAuth();

  const cartQuery = useQuery({
    queryKey: ["cart"],
    queryFn: cartApi.list,
    enabled: isAuthenticated,
  });

  const addMutation = useMutation({
    mutationFn: (data: CartItemAddPayload) => cartApi.add(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cart"] });
      toast.success("Added to cart!");
    },
    onError: () => toast.error("Failed to add to cart"),
  });

  const removeMutation = useMutation({
    mutationFn: (itemId: number) => cartApi.remove(itemId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cart"] });
      toast.success("Removed from cart");
    },
    onError: () => toast.error("Failed to remove item"),
  });

  const updateMutation = useMutation({
    mutationFn: ({ itemId, quantity }: { itemId: number; quantity: number }) =>
      cartApi.updateQuantity(itemId, quantity),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cart"] });
    },
    onError: () => toast.error("Failed to update quantity"),
  });

  const clearMutation = useMutation({
    mutationFn: cartApi.clear,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cart"] });
      toast.success("Cart cleared");
    },
  });

  const items = cartQuery.data ?? [];
  const totalItems = items.reduce((s, i) => s + i.quantity, 0);
  const totalPrice = items.reduce(
    (s, i) => s + Number(i.product.price) * i.quantity,
    0
  );

  return {
    items,
    totalItems,
    totalPrice,
    isLoading: cartQuery.isLoading,
    addToCart: addMutation.mutate,
    removeFromCart: removeMutation.mutate,
    updateQuantity: updateMutation.mutate,
    clearCart: clearMutation.mutate,
    isAdding: addMutation.isPending,
  };
}
