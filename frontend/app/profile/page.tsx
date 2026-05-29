"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { MapPin, Trash2, User } from "lucide-react";
import { authApi, deliveryApi } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { getErrorMessage } from "@/lib/format";

export default function ProfilePage() {
  const queryClient = useQueryClient();
  const { user, isAuthenticated, setUser } = useAuth();
  const [address, setAddress] = useState({
    full_name: "",
    phone: "",
    country: "",
    city: "",
    street: "",
    postal_code: "",
    is_default: true,
  });

  const addressesQuery = useQuery({
    queryKey: ["addresses"],
    queryFn: deliveryApi.addresses,
    enabled: isAuthenticated,
  });

  const addressMutation = useMutation({
    mutationFn: () => deliveryApi.createAddress(address),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["addresses"] });
      toast.success("Address saved");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const deleteAddressMutation = useMutation({
    mutationFn: deliveryApi.deleteAddress,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["addresses"] });
      toast.success("Address deleted");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  if (!isAuthenticated) {
    return (
      <div className="app-page">
        <section className="shop-state">
          <User size={38} />
          <h2>Log in to view profile</h2>
        </section>
      </div>
    );
  }

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Profile</h1>
            <p>{user?.role}</p>
          </div>
        </div>
        {user && <ProfileForm key={user.id} user={user} setUser={setUser} />}
      </section>

      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h2>Addresses</h2>
            <p>Delivery addresses connected to checkout.</p>
          </div>
        </div>
        <div className="app-list">
          {(addressesQuery.data ?? []).map((item) => (
            <AddressEditor
              key={item.id}
              address={item}
              onDelete={() => deleteAddressMutation.mutate(item.id)}
            />
          ))}
        </div>
        <form
          className="app-form wide"
          onSubmit={(event) => {
            event.preventDefault();
            addressMutation.mutate();
          }}
        >
          <label>
            Full name
            <input value={address.full_name} onChange={(event) => setAddress({ ...address, full_name: event.target.value })} />
          </label>
          <label>
            Phone
            <input value={address.phone} onChange={(event) => setAddress({ ...address, phone: event.target.value })} />
          </label>
          <label>
            Country
            <input value={address.country} onChange={(event) => setAddress({ ...address, country: event.target.value })} />
          </label>
          <label>
            City
            <input value={address.city} onChange={(event) => setAddress({ ...address, city: event.target.value })} />
          </label>
          <label>
            Street
            <input value={address.street} onChange={(event) => setAddress({ ...address, street: event.target.value })} />
          </label>
          <label>
            Postal code
            <input value={address.postal_code} onChange={(event) => setAddress({ ...address, postal_code: event.target.value })} />
          </label>
          <button className="app-button" disabled={addressMutation.isPending} type="submit">
            <MapPin size={18} />
            Add address
          </button>
        </form>
      </section>
    </div>
  );
}

function AddressEditor({
  address,
  onDelete,
}: {
  address: Awaited<ReturnType<typeof deliveryApi.addresses>>[number];
  onDelete: () => void;
}) {
  const queryClient = useQueryClient();
  const [draft, setDraft] = useState({
    full_name: address.full_name,
    phone: address.phone,
    country: address.country,
    city: address.city,
    street: address.street,
    postal_code: address.postal_code,
    is_default: address.is_default,
  });

  const updateMutation = useMutation({
    mutationFn: () => deliveryApi.updateAddress(address.id, draft),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["addresses"] });
      toast.success("Address updated");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  return (
    <form
      className="app-form wide"
      onSubmit={(event) => {
        event.preventDefault();
        updateMutation.mutate();
      }}
    >
      <h3>{address.full_name}</h3>
      <label>
        Full name
        <input value={draft.full_name} onChange={(event) => setDraft({ ...draft, full_name: event.target.value })} />
      </label>
      <label>
        Phone
        <input value={draft.phone} onChange={(event) => setDraft({ ...draft, phone: event.target.value })} />
      </label>
      <label>
        Country
        <input value={draft.country} onChange={(event) => setDraft({ ...draft, country: event.target.value })} />
      </label>
      <label>
        City
        <input value={draft.city} onChange={(event) => setDraft({ ...draft, city: event.target.value })} />
      </label>
      <label>
        Street
        <input value={draft.street} onChange={(event) => setDraft({ ...draft, street: event.target.value })} />
      </label>
      <label>
        Postal code
        <input value={draft.postal_code} onChange={(event) => setDraft({ ...draft, postal_code: event.target.value })} />
      </label>
      <div className="app-actions">
        <button className="app-button" disabled={updateMutation.isPending} type="submit">
          Update address
        </button>
        <button className="app-button danger" onClick={onDelete} type="button">
          <Trash2 size={16} />
          Delete
        </button>
      </div>
    </form>
  );
}

function ProfileForm({
  user,
  setUser,
}: {
  user: NonNullable<ReturnType<typeof useAuth>["user"]>;
  setUser: ReturnType<typeof useAuth>["setUser"];
}) {
  const [fullName, setFullName] = useState(user.full_name);
  const [email, setEmail] = useState(user.email);

  const profileMutation = useMutation({
    mutationFn: () => authApi.updateProfile({ full_name: fullName, email }),
    onSuccess: (updated) => {
      setUser(updated);
      toast.success("Profile updated");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  return (
    <form
      className="app-form wide"
      onSubmit={(event) => {
        event.preventDefault();
        profileMutation.mutate();
      }}
    >
      <label>
        Full name
        <input value={fullName} onChange={(event) => setFullName(event.target.value)} />
      </label>
      <label>
        Email
        <input value={email} onChange={(event) => setEmail(event.target.value)} type="email" />
      </label>
      <button className="app-button" disabled={profileMutation.isPending} type="submit">
        Save profile
      </button>
    </form>
  );
}
