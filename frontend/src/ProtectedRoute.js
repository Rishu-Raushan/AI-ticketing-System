import React from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "./auth";

export default function ProtectedRoute({ children, adminOnly }) {
  const { token, user } = useAuth();
  const location = useLocation();

  console.log("ProtectedRoute check:", {
    path: location.pathname,
    adminOnly: adminOnly,
    token: token ? "exists" : "missing",
    user: user,
    isAdmin: user?.is_admin
  });

  // If no token, redirect to login
  if (!token) {
    console.log("No token found, redirecting to login");
    return <Navigate to="/" />;
  }

  // If this is an admin route and user is not admin, redirect to dashboard
  if (adminOnly) {
    console.log("Admin only route check:", {
      user: user,
      isAdmin: user?.is_admin
    });
    
    if (!user || !user.is_admin) {
      console.log("Redirecting from admin route - user is not admin");
      return <Navigate to="/dashboard" state={{ from: location }} />;
    }
  }

  return children;
}
