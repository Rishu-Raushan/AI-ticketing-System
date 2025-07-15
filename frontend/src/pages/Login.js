import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import axios from "axios";
import api from "../api";
import { useAuth } from "../auth";
import { Box, Button, TextField, Typography, Paper } from "@mui/material";

function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const { login } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      console.log("Login attempt for user:", username);
      
      // Login to get token with detailed logging
      console.log("Sending login POST request to /auth/login");
      const res = await api.post(
        "/auth/login",
        new URLSearchParams({
          username,
          password,
        }),
        {
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
          },
        }
      );
      
      const token = res.data.access_token;
      console.log("Login successful, token received");
      
      // Set token in API client for subsequent requests
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      
      // Fetch user data to get role information
      try {
        const userRes = await api.get('/users/me');
        console.log("User data retrieved:", userRes.data);
        console.log("Is admin?", userRes.data.is_admin);
        
        // Store both token and user data
        login(token, userRes.data);
        
        // Navigate to admin dashboard if user is admin, otherwise to regular dashboard
        if (userRes.data.is_admin) {
          console.log("User is admin, redirecting to admin dashboard");
          navigate("/admin");
        } else {
          console.log("User is not admin, redirecting to regular dashboard");
          navigate("/dashboard");
        }
      } catch (userErr) {
        // If user data fetch fails, just use basic info
        console.error("Error fetching user data:", userErr);
        login(token, { username });
        navigate("/dashboard");
      }
    } catch (err) {
      console.error("Login error:", err);
      if (err.response) {
        console.error("Error response:", err.response.status, err.response.data);
        setError(err.response.data?.detail || "Invalid credentials");
      } else if (err.request) {
        console.error("Error request:", err.request);
        setError("Network error. Please check if the server is running.");
      } else {
        console.error("Error message:", err.message);
        setError(err.message || "An unknown error occurred");
      }
    }
  };

  return (
    <Box
      display="flex"
      justifyContent="center"
      alignItems="center"
      minHeight="100vh"
    >
      <Paper elevation={3} sx={{ p: 4, minWidth: 320 }}>
        <Typography variant="h5" mb={2}>
          RNTBCI AI Service Connect Portal
        </Typography>
        <form onSubmit={handleSubmit}>
          <TextField
            label="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            fullWidth
            margin="normal"
          />
          <TextField
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            fullWidth
            margin="normal"
          />
          <Button type="submit" variant="contained" color="primary" fullWidth>
            Login
          </Button>
        </form>
        {error && (
          <Typography color="error" mt={2}>
            {error}
          </Typography>
        )}
        <Box mt={2} textAlign="center">
          <Typography variant="body2">
            Don't have an account? <Link to="/register">Sign up here</Link>
          </Typography>
        </Box>
      </Paper>
    </Box>
  );
}

export default Login;
