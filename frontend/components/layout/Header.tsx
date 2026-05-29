"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Search,
  ShoppingCart,
  Bell,
  User,
  Menu,
  X,
  LogOut,
  Store,
  Package,
  ChevronDown,
  Moon,
  Sun,
  MessageCircle,
} from "lucide-react";
import { useAuth } from "@/lib/hooks/useAuth";
import { useCart } from "@/lib/hooks/useCart";
import { useNotifications } from "@/lib/hooks/useNotifications";

export function Header() {
  const router = useRouter();
  const { user, isAuthenticated, isSeller, logout } = useAuth();
  const { totalItems } = useCart();
  const { unreadCount } = useNotifications();
  const [searchQuery, setSearchQuery] = useState("");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [theme, setTheme] = useState<"light" | "dark">(() => {
    if (typeof window === "undefined") return "light";
    return localStorage.getItem("theme") === "dark" ? "dark" : "light";
  });

  React.useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  const toggleTheme = () => {
    const nextTheme = theme === "dark" ? "light" : "dark";
    setTheme(nextTheme);
    localStorage.setItem("theme", nextTheme);
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?query=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery("");
    }
  };

  return (
    <header className="header" id="main-header">
      <div className="header-inner">
        {/* Logo */}
        <Link href="/" className="header-logo" id="header-logo">
          <Store size={28} />
          <span>Marketplace</span>
        </Link>

        {/* Search */}
        <form className="header-search" onSubmit={handleSearch} id="header-search-form">
          <Search size={18} className="header-search-icon" />
          <input
            type="text"
            placeholder="Search products..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="header-search-input"
            id="header-search-input"
          />
        </form>

        {/* Nav */}
        <nav className="header-nav" id="header-nav">
          <Link href="/market" className="header-nav-link" id="nav-markets">
            Markets
          </Link>

          {isSeller && (
            <Link href="/seller" className="header-nav-link" id="nav-seller">
              <Package size={18} />
              <span>Dashboard</span>
            </Link>
          )}

          {isAuthenticated && (
            <>
              <Link href="/chat" className="header-icon-btn" id="nav-chat" title="Chat">
                <MessageCircle size={20} />
              </Link>

              <Link href="/notifications" className="header-icon-btn" id="nav-notifications" title="Notifications">
                <Bell size={20} />
                {unreadCount > 0 && (
                  <span className="header-badge">{unreadCount > 9 ? "9+" : unreadCount}</span>
                )}
              </Link>

              <Link href="/cart" className="header-icon-btn" id="nav-cart" title="Cart">
                <ShoppingCart size={20} />
                {totalItems > 0 && (
                  <span className="header-badge">{totalItems > 9 ? "9+" : totalItems}</span>
                )}
              </Link>
            </>
          )}

          <button className="header-icon-btn" onClick={toggleTheme} title="Toggle theme" type="button">
            {theme === "dark" ? <Sun size={20} /> : <Moon size={20} />}
          </button>

          {isAuthenticated ? (
            <div className="header-user-menu">
              <button
                className="header-user-btn"
                onClick={() => setUserMenuOpen(!userMenuOpen)}
                id="user-menu-trigger"
              >
                <User size={20} />
                <span className="header-user-name">{user?.full_name?.split(" ")[0]}</span>
                <ChevronDown size={14} />
              </button>
              {userMenuOpen && (
                <div className="header-dropdown" id="user-dropdown">
                  <Link
                    href="/profile"
                    className="header-dropdown-item"
                    onClick={() => setUserMenuOpen(false)}
                  >
                    <User size={16} />
                    Profile
                  </Link>
                  <Link
                    href="/chat"
                    className="header-dropdown-item"
                    onClick={() => setUserMenuOpen(false)}
                  >
                    <MessageCircle size={16} />
                    Chat
                  </Link>
                  <Link
                    href="/orders"
                    className="header-dropdown-item"
                    onClick={() => setUserMenuOpen(false)}
                  >
                    <Package size={16} />
                    Orders
                  </Link>
                  <button
                    className="header-dropdown-item header-dropdown-danger"
                    onClick={() => {
                      logout();
                      setUserMenuOpen(false);
                      router.push("/");
                    }}
                  >
                    <LogOut size={16} />
                    Log out
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="header-auth-btns">
              <Link href="/login" className="btn btn-ghost btn-sm" id="nav-login">
                Log in
              </Link>
              <Link href="/signup" className="btn btn-primary btn-sm" id="nav-signup">
                Sign up
              </Link>
            </div>
          )}
        </nav>

        {/* Mobile */}
        <button
          className="header-mobile-toggle"
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          aria-label="Toggle menu"
          id="mobile-menu-toggle"
        >
          {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {/* Mobile menu */}
      {mobileMenuOpen && (
        <div className="header-mobile-menu" id="mobile-menu">
          <form className="header-mobile-search" onSubmit={handleSearch}>
            <Search size={18} />
            <input
              type="text"
              placeholder="Search..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </form>
          <Link href="/market" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
            Markets
          </Link>
          <button className="header-mobile-link" onClick={toggleTheme} type="button">
            {theme === "dark" ? "Light theme" : "Dark theme"}
          </button>
          {isSeller && (
            <Link href="/seller" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
              Seller Dashboard
            </Link>
          )}
          {isAuthenticated ? (
            <>
              <Link href="/cart" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
                Cart {totalItems > 0 && `(${totalItems})`}
              </Link>
              <Link href="/chat" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
                Chat
              </Link>
              <Link href="/notifications" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
                Notifications {unreadCount > 0 && `(${unreadCount})`}
              </Link>
              <Link href="/orders" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
                Orders
              </Link>
              <Link href="/profile" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
                Profile
              </Link>
              <button
                className="header-mobile-link header-mobile-danger"
                onClick={() => {
                  logout();
                  setMobileMenuOpen(false);
                  router.push("/");
                }}
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <Link href="/login" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
                Log in
              </Link>
              <Link href="/signup" className="header-mobile-link" onClick={() => setMobileMenuOpen(false)}>
                Sign up
              </Link>
            </>
          )}
        </div>
      )}
    </header>
  );
}
