import React from "react";
import { Store } from "lucide-react";

export function Footer() {
  return (
    <footer className="footer" id="main-footer">
      <div className="footer-inner">
        <div className="footer-brand">
          <Store size={22} />
          <span>Marketplace</span>
        </div>
        <div className="footer-links">
          <a href="/market">Markets</a>
          <a href="/search">Products</a>
        </div>
        <p className="footer-copy">&copy; {new Date().getFullYear()} Marketplace. All rights reserved.</p>
      </div>
    </footer>
  );
}
