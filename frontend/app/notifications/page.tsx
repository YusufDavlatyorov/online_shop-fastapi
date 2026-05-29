"use client";

import { Bell } from "lucide-react";
import { useAuth } from "@/lib/hooks/useAuth";
import { useNotifications } from "@/lib/hooks/useNotifications";
import { formatDate } from "@/lib/format";

export default function NotificationsPage() {
  const { isAuthenticated } = useAuth();
  const { notifications, isLoading } = useNotifications();

  if (!isAuthenticated) {
    return (
      <div className="app-page">
        <section className="shop-state">
          <Bell size={38} />
          <h2>Log in to view notifications</h2>
        </section>
      </div>
    );
  }

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Notifications</h1>
            <p>Realtime and saved account notifications.</p>
          </div>
          <span className="status-pill">{notifications.length} total</span>
        </div>
      </section>

      <section className="app-list">
        {notifications.map((notification) => (
          <article className="app-row" key={`${notification.id}-${notification.created_at}`}>
            <div>
              <h3>{notification.is_read ? "Read" : "Unread"}</h3>
              <p>{notification.message}</p>
              <p>{formatDate(notification.created_at)}</p>
            </div>
          </article>
        ))}
        {!isLoading && notifications.length === 0 && (
          <section className="shop-state compact">
            <Bell size={38} />
            <h2>No notifications</h2>
          </section>
        )}
      </section>
    </div>
  );
}
