import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./auth";
import { CustomThemeProvider, useThemeMode } from "./ThemeContext";
import Button from "@mui/material/Button";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import TicketDetail from "./pages/TicketDetail";
import AdminDashboard from "./pages/AdminDashboard";
import ProtectedRoute from "./ProtectedRoute";

function App() {
  return (
    <CustomThemeProvider>
      {/* Theme toggle hidden for consistent dark UI */}
      {/* <ThemeToggleButton /> */}
      <AuthProvider>
        <Router>
          <Routes>
            <Route path="/" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/ticket/:id"
              element={
                <ProtectedRoute>
                  <TicketDetail />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin"
              element={
                <ProtectedRoute adminOnly>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />
          </Routes>
        </Router>
      </AuthProvider>
    </CustomThemeProvider>
  );
}

function ThemeToggleButton() {
  const { mode, toggleTheme } = useThemeMode();
  return (
    <Button
      onClick={toggleTheme}
      style={{ position: "fixed", top: 10, right: 10 }}
      variant="outlined"
    >
      {mode === "light" ? "Dark Mode" : "Light Mode"}
    </Button>
  );
}

export default App;
