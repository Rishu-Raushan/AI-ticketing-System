import React, { useEffect, useState } from "react";
import api from "../api";
import { useAuth } from "../auth";
import { useThemeMode } from "../ThemeContext";
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  AppBar,
  Toolbar,
  Container,
  Card,
  CardContent,
  IconButton,
  Select,
  MenuItem,
  InputLabel,
  FormControl,
  Snackbar,
  Alert,
  InputAdornment,
  Chip,
  Divider,
  Tab,
  Tabs
} from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import EditIcon from "@mui/icons-material/Edit";
import SaveIcon from "@mui/icons-material/Save";
import CancelIcon from "@mui/icons-material/Cancel";
import LogoutIcon from "@mui/icons-material/Logout";
import DashboardIcon from "@mui/icons-material/Dashboard";
import PeopleIcon from "@mui/icons-material/People";
import AssignmentIcon from "@mui/icons-material/Assignment";
import { Link } from "react-router-dom";
import TicketAnalyticsDashboard from "../components/TicketAnalyticsDashboard";
import ModeratorManagement from "../components/ModeratorManagement";

// TabPanel component to handle tab content display
function TabPanel(props) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`admin-tabpanel-${index}`}
      aria-labelledby={`admin-tab-${index}`}
      {...other}
    >
      {value === index && (
        <Box sx={{ pt: 3 }}>
          {children}
        </Box>
      )}
    </div>
  );
}

function AdminDashboard() {
  const { token, user, logout } = useAuth();
  const { mode } = useThemeMode();
  const [users, setUsers] = useState([]);
  const [filteredUsers, setFilteredUsers] = useState([]);
  const [editingUserId, setEditingUserId] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [notification, setNotification] = useState({
    open: false,
    message: "",
    severity: "success"
  });
  const [formData, setFormData] = useState({
    role: "",
    skills: ""
  });
  
  // Add tab state
  const [tabValue, setTabValue] = useState(0);
  
  // Debug logging
  useEffect(() => {
    console.log("AdminDashboard mounted with:", { 
      token: token ? "Token exists" : "No token", 
      user: user,
      isAdmin: user?.is_admin 
    });
    
    if (!token) {
      showNotification("No authentication token found", "error");
    }
    
    if (!user) {
      showNotification("User data not found", "error");
    } else if (!user.is_admin) {
      showNotification("User is not an admin", "error");
    }
    
    fetchUsers();
  }, [token, user]);
  
  const fetchUsers = async () => {
    try {
      console.log("Fetching users with token:", token ? "Token exists" : "No token");
      if (!token) {
        showNotification("No authentication token available", "error");
        return;
      }
      
      // Ensure token is in the headers
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      
      const res = await api.get("/users/admin/list");
      console.log("Users API response:", res.data);
      
      setUsers(res.data);
      setFilteredUsers(res.data);
      showNotification("User data loaded successfully", "success");
    } catch (err) {
      console.error("Error fetching users:", err);
      console.error("Error details:", err.response?.data);
      showNotification(`Failed to load users: ${err.response?.data?.detail || err.message}`, "error");
    }
  };
  
  const handleEditClick = (user) => {
    setEditingUserId(user._id);
    setFormData({
      role: user.is_admin ? "admin" : (user.is_moderator ? "moderator" : "user"),
      skills: user.skills?.join(", ") || ""
    });
  };
  
  const handleUpdate = async () => {
    try {
      let roleUpdated = false;
      let skillsUpdated = false;
      
      console.log("Starting user update:", {
        userId: editingUserId,
        formData,
        currentRole: users.find(u => u._id === editingUserId)?.is_admin ? "admin" : 
                    (users.find(u => u._id === editingUserId)?.is_moderator ? "moderator" : "user")
      });
      
      // Process skills
      const skills = formData.skills
        .split(",")
        .map(skill => skill.trim())
        .filter(Boolean);
      
      // Determine role changes
      const selectedUser = users.find(u => u._id === editingUserId);
      const currentRole = selectedUser.is_admin ? "admin" : (selectedUser.is_moderator ? "moderator" : "user");
      
      // Only make API calls if something changed
      if (currentRole !== formData.role) {
        // Handle role changes
        if (formData.role === "admin") {
          await api.post(`/users/admin/${editingUserId}/promote`);
          if (selectedUser.is_moderator) {
            await api.post(`/users/admin/${editingUserId}/remove-moderator`);
          }
          roleUpdated = true;
        } else if (formData.role === "moderator") {
          if (selectedUser.is_admin) {
            await api.post(`/users/admin/${editingUserId}/demote`);
          }
          
          // Process skills for moderator
          const skills = formData.skills
            .split(",")
            .map(skill => skill.trim())
            .filter(Boolean);
            
          console.log("Making moderator with skills:", skills);
          
          // Pass skills directly with the moderator creation request
          await api.post(`/users/admin/${editingUserId}/make-moderator`, { 
            skills: skills 
          });
          
          roleUpdated = true;
        } else if (formData.role === "user") {
          if (selectedUser.is_admin) {
            await api.post(`/users/admin/${editingUserId}/demote`);
          }
          if (selectedUser.is_moderator) {
            await api.post(`/users/admin/${editingUserId}/remove-moderator`);
          }
          roleUpdated = true;
        }
      }
      
      // Update skills if needed
      if (skills.join(",") !== (selectedUser.skills || []).join(",")) {
        console.log("Updating skills:", {
          userId: editingUserId,
          skills: skills,
          endpoint: `/users/admin/${editingUserId}/update-skills`
        });
        try {
          const response = await api.post(`/users/admin/${editingUserId}/update-skills`, { skills });
          console.log("Skills update response:", response.data);
          skillsUpdated = true;
        } catch (skillError) {
          console.error("Skills update error:", skillError.response?.data || skillError);
          showNotification(`Skills update failed: ${skillError.response?.data?.detail || skillError.message}`, "error");
          throw skillError;
        }
      }
      
      // Reset and refresh
      setEditingUserId(null);
      setFormData({ role: "", skills: "" });
      fetchUsers();
      
      if (roleUpdated || skillsUpdated) {
        showNotification("User updated successfully");
      } else {
        showNotification("No changes were made");
      }
    } catch (err) {
      console.error("Error updating user:", err);
      showNotification("Failed to update user", "error");
    }
  };
  
  const handleSearch = (e) => {
    const query = e.target.value.toLowerCase();
    setSearchQuery(query);
    setFilteredUsers(
      users.filter((user) => 
        user.email.toLowerCase().includes(query) ||
        user.username.toLowerCase().includes(query)
      )
    );
  };
  
  const showNotification = (message, severity = "success") => {
    console.log(`NOTIFICATION [${severity}]: ${message}`);
    setNotification({
      open: true,
      message,
      severity
    });
  };
  
  // Handle tab change
  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  return (
    <Box sx={{ 
      display: 'flex', 
      flexDirection: 'column', 
      minHeight: '100vh', 
      bgcolor: mode === 'dark' ? '#121212' : '#f5f5f5'
    }}>
      {/* Header */}
      <AppBar position="static" sx={{ 
        bgcolor: mode === 'dark' ? '#1a1f2c' : '#3f51b5',
        boxShadow: 3
      }}>
        <Toolbar>
          <Typography variant="h5" component="div" sx={{ flexGrow: 1, fontWeight: 600 }}>
            Ticket AI System
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <Typography variant="subtitle1" sx={{ mr: 2 }}>
              Hi, {user?.username || 'Admin'}
            </Typography>
            <Button 
              color="inherit" 
              component={Link} 
              to="/dashboard"
              sx={{ mr: 1 }}
            >
              Dashboard
            </Button>
            <Button 
              color="inherit" 
              onClick={logout} 
              endIcon={<LogoutIcon />}
            >
              Logout
            </Button>
          </Box>
        </Toolbar>
      </AppBar>

      {/* Main content */}
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Box sx={{
          backgroundColor: mode === 'dark' ? '#1e1e2f' : 'white',
          borderRadius: 2,
          padding: 3,
          boxShadow: 2
        }}>
          <Typography variant="h4" gutterBottom fontWeight={500} sx={{ mb: 3 }}>
            Admin Control Panel
          </Typography>
          
          <Tabs 
            value={tabValue} 
            onChange={handleTabChange} 
            sx={{ 
              borderBottom: 1, 
              borderColor: 'divider',
              mb: 2
            }}
          >
            <Tab 
              icon={<DashboardIcon />} 
              label="Analytics" 
              iconPosition="start"
            />
            <Tab 
              icon={<PeopleIcon />} 
              label="User Management" 
              iconPosition="start"
            />
            <Tab 
              icon={<AssignmentIcon />} 
              label="Moderators" 
              iconPosition="start"
            />
          </Tabs>
          
          {/* Analytics Tab */}
          <TabPanel value={tabValue} index={0}>
            <TicketAnalyticsDashboard />
          </TabPanel>
          
          {/* User Management Tab */}
          <TabPanel value={tabValue} index={1}>
            <TextField
              fullWidth
              variant="outlined"
              placeholder="Search by email or username"
              value={searchQuery}
              onChange={handleSearch}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon />
                  </InputAdornment>
                ),
                sx: { borderRadius: 1 }
              }}
              sx={{ mb: 3 }}
            />
            
            {filteredUsers.map((user) => (
              <Card 
                key={user._id} 
                sx={{ 
                  mb: 2, 
                  bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
                  borderRadius: 2,
                  boxShadow: 1
                }}
              >
                <CardContent>
                  <Typography variant="body1" sx={{ mb: 1 }}>
                    <strong>Email:</strong> {user.email}
                  </Typography>
                  
                  <Typography variant="body1" sx={{ mb: 1 }}>
                    <strong>Username:</strong> {user.username}
                  </Typography>
                  
                  <Typography variant="body1" sx={{ mb: 1 }}>
                    <strong>Current Role:</strong> {user.is_admin ? "admin" : (user.is_moderator ? "moderator" : "user")}
                  </Typography>
                  
                  <Typography variant="body1" sx={{ mb: 2 }}>
                    <strong>Skills:</strong> {user.skills && user.skills.length > 0 ? user.skills.join(", ") : "N/A"}
                  </Typography>

                {editingUserId === user._id ? (
                  <Box sx={{ mt: 2 }}>
                    <FormControl fullWidth sx={{ mb: 2 }}>
                      <InputLabel id="role-select-label">Role</InputLabel>
                      <Select
                        labelId="role-select-label"
                        value={formData.role}
                        label="Role"
                        onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                      >
                        <MenuItem value="user">User</MenuItem>
                        <MenuItem value="moderator">Moderator</MenuItem>
                        <MenuItem value="admin">Admin</MenuItem>
                      </Select>
                    </FormControl>
                    
                    <TextField
                      fullWidth
                      label="Skills (comma-separated)"
                      value={formData.skills}
                      onChange={(e) => setFormData({ ...formData, skills: e.target.value })}
                      placeholder="react, full stack, express, etc."
                      sx={{ mb: 2 }}
                    />
                    
                    <Box sx={{ display: 'flex', gap: 1 }}>
                      <Button 
                        variant="contained" 
                        color="success" 
                        startIcon={<SaveIcon />}
                        onClick={handleUpdate}
                        className="btn btn-success btn-sm"
                      >
                        Save
                      </Button>
                      <Button 
                        variant="outlined" 
                        startIcon={<CancelIcon />}
                        onClick={() => setEditingUserId(null)}
                        className="btn btn-ghost btn-sm"
                      >
                        Cancel
                      </Button>
                    </Box>
                  </Box>
                ) : (
                  <Button 
                    variant="contained"
                    startIcon={<EditIcon />}
                    onClick={() => handleEditClick(user)}
                    className="btn btn-primary btn-sm mt-2"
                    sx={{ 
                      bgcolor: mode === 'dark' ? '#6366F1' : '#3f51b5',
                      '&:hover': {
                        bgcolor: mode === 'dark' ? '#4F46E5' : '#303f9f',
                      }
                    }}
                  >
                    Edit
                  </Button>
                )}
              </CardContent>
            </Card>
          ))}
          </TabPanel>
          
          {/* Moderator Management Tab */}
          <TabPanel value={tabValue} index={2}>
            <ModeratorManagement />
          </TabPanel>
        </Box>

        {/* Notification snackbar */}
        <Snackbar
          open={notification.open}
          autoHideDuration={6000}
          onClose={() => setNotification({...notification, open: false})}
          anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
        >
          <Alert 
            onClose={() => setNotification({...notification, open: false})} 
            severity={notification.severity}
            variant="filled"
          >
            {notification.message}
          </Alert>
        </Snackbar>
      </Container>
    </Box>
  );
}

export default AdminDashboard;
