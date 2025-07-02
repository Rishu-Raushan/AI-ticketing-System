import React, { createContext, useContext, useState, useEffect } from "react";
import api from "./api";

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("token"));
  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem("user");
    return savedUser ? JSON.parse(savedUser) : null;
  });

  // If we have a token but no user, try to fetch user data
  useEffect(() => {
    const fetchUserData = async () => {
      if (token && !user) {
        console.log("🔄 Auth provider: Attempting to fetch user data...");
        try {
          api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
          const userRes = await api.get('/users/me');
          console.log("✅ Auth provider fetched user data:", userRes.data);
          setUser(userRes.data);
          localStorage.setItem("user", JSON.stringify(userRes.data));
        } catch (err) {
          console.error("❌ Failed to fetch user data:", err);
          console.error("Error details:", err.response?.status, err.response?.data);
          // If API call fails, clear token - it may be expired
          if (err.response?.status === 401) {
            console.log("🔑 Token appears to be expired, clearing auth data");
            setToken(null);
            setUser(null);
            localStorage.removeItem("token");
            localStorage.removeItem("user");
          }
        }
      }
    };
    
    fetchUserData();
  }, [token, user]);

  const login = (token, user) => {
    // Enhanced login with verbose logging
    console.log("LOGIN CALLED with:", { 
      token: token ? "Token exists" : "No token", 
      user: user, 
      isAdmin: user?.is_admin 
    });
    setToken(token);
    setUser(user);
    localStorage.setItem("token", token);
    localStorage.setItem("user", JSON.stringify(user));
    console.log("Logged in user:", user);
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem("token");
    localStorage.removeItem("user");
  };

  return (
    <AuthContext.Provider value={{ token, user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
