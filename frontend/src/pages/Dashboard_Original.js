import React, { useEffect, useState } from "react";
import api from "../api";
import { useAuth } from "../auth";
import { Link } from "react-router-dom";
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Container,
  Card,
  CardContent,
  AppBar,
  Toolbar,
  IconButton,
  InputAdornment,
  CircularProgress,
  Divider,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Snackbar,
  Alert,
  Grid,
  Chip,
  Badge,
  Tabs,
  Tab,
} from "@mui/material";
import SendIcon from "@mui/icons-material/Send";
import LogoutIcon from "@mui/icons-material/Logout";
import AdminPanelSettingsIcon from "@mui/icons-material/AdminPanelSettings";
import AssignmentIcon from "@mui/icons-material/Assignment";
import PendingActionsIcon from "@mui/icons-material/PendingActions";
import PersonIcon from "@mui/icons-material/Person";
import SupervisorAccountIcon from "@mui/icons-material/SupervisorAccount";

function Dashboard() {
  const { token, user, logout } = useAuth();
  const [tickets, setTickets] = useState([]);
  const [assignedTickets, setAssignedTickets] = useState([]);
  const [unassignedTickets, setUnassignedTickets] = useState([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");
  const [showSuccessAlert, setShowSuccessAlert] = useState(false);
  const [tabValue, setTabValue] = useState(0);

  // Role-based variables
  const isModerator = user?.is_moderator || user?.is_admin;
  const isAdmin = user?.is_admin;

  // Fetch tickets based on user role
  const fetchTickets = async () => {
    try {
      setLoading(true);
      const res = await api.get("/tickets/search");
      setTickets(res.data);
      
      // If moderator, also fetch assigned and unassigned tickets
      if (isModerator) {
        try {
          const assignedRes = await api.get("/tickets/assigned");
          setAssignedTickets(assignedRes.data);
        } catch (err) {
          console.log("Could not fetch assigned tickets:", err);
        }
        
        try {
          const unassignedRes = await api.get("/tickets/unassigned");
          setUnassignedTickets(unassignedRes.data);
        } catch (err) {
          console.log("Could not fetch unassigned tickets:", err);
        }
      }
      
      setError("");
    } catch (err) {
      console.error("Error fetching tickets:", err);
      setError("Failed to fetch tickets. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (token) {
      fetchTickets();
    }
  }, [token]);

  // Handle ticket submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim() || !description.trim()) {
      setError("Title and description are required");
      return;
    }

    try {
      setLoading(true);
      setError("");
      
      // Use the AI-enhanced ticket creation endpoint
      await api.post("/tickets/ai-create", { title, description });
      
      // Clear form & show success message
      setTitle("");
      setDescription("");
      setSuccessMessage("Ticket created successfully!");
      setShowSuccessAlert(true);
      
      // Refresh tickets list
      fetchTickets();
    } catch (err) {
      console.error("Error creating ticket:", err);
      setError(err.response?.data?.detail || "Failed to create ticket. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', bgcolor: 'background.default' }}>
      {/* Header Bar */}
      <AppBar position="static" sx={{ bgcolor: '#1a1f2c' }}>
        <Toolbar>
          <Typography variant="h5" component="div" sx={{ flexGrow: 1, fontWeight: 600 }}>
            Ticket AI
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <Typography variant="subtitle1" sx={{ mr: 2 }}>
              Hi, {user?.username || 'User'}
            </Typography>
            {user?.is_admin && (
              <IconButton 
                color="inherit" 
                component={Link} 
                to="/admin"
                sx={{ mr: 1 }}
                title="Admin Dashboard"
              >
                <AdminPanelSettingsIcon />
              </IconButton>
            )}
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

      {/* Main Content */}
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4, flexGrow: 1 }}>
        {/* Create Ticket Section */}
        <Paper 
          elevation={3} 
          sx={{ 
            p: 4, 
            mb: 4, 
            borderRadius: 2,
            backgroundColor: '#1a1f2c',
            color: 'white'
          }}
        >
          <Typography variant="h4" gutterBottom fontWeight={500} sx={{ mb: 3 }}>
            Create Ticket
          </Typography>
          
          <form onSubmit={handleSubmit}>
            <TextField
              label="Ticket Title"
              fullWidth
              margin="normal"
              variant="outlined"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
              InputProps={{
                sx: { borderRadius: 1 }
              }}
              sx={{ mb: 2, backgroundColor: 'rgba(255,255,255,0.05)' }}
            />
            
            <TextField
              label="Ticket Description"
              fullWidth
              multiline
              rows={4}
              margin="normal"
              variant="outlined"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
              InputProps={{
                sx: { borderRadius: 1 }
              }}
              sx={{ mb: 3, backgroundColor: 'rgba(255,255,255,0.05)' }}
            />
            
            <Button
              type="submit"
              variant="contained"
              color="primary"
              size="large"
              disabled={loading}
              sx={{ 
                borderRadius: 1,
                bgcolor: '#6366F1',
                '&:hover': {
                  bgcolor: '#4F46E5',
                }
              }}
            >
              {loading ? <CircularProgress size={24} color="inherit" /> : 'Submit Ticket'}
            </Button>
          </form>
        </Paper>

        {/* Role-based Dashboard Sections */}
        <Grid container spacing={4}>
          {/* User Tickets Section */}
          <Grid item xs={12} md={8}>
            <Paper 
              elevation={3} 
              sx={{ 
                p: 4, 
                borderRadius: 2,
                backgroundColor: '#1a1f2c',
                color: 'white'
              }}
            >
              <Typography variant="h4" gutterBottom fontWeight={500} sx={{ mb: 3 }}>
                My Tickets
              </Typography>
              
              {loading && <CircularProgress sx={{ display: 'block', mx: 'auto', my: 3 }} />}
              
              {error && (
                <Alert severity="error" sx={{ mb: 3 }}>
                  {error}
                </Alert>
              )}
              
              {tickets.length === 0 && !loading ? (
                <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: 'text.secondary' }}>
                  No tickets found. Create your first ticket above!
                </Typography>
              ) : (
                tickets.map((ticket) => (
                  <Card 
                    key={ticket._id || ticket.id} 
                    sx={{ 
                      mb: 2, 
                      backgroundColor: '#272e3f',
                      '&:hover': {
                        boxShadow: '0 4px 20px rgba(0,0,0,0.25)',
                      },
                      transition: 'all 0.3s ease',
                      borderRadius: 2,
                      cursor: 'pointer'
                    }}
                    component={Link}
                    to={`/ticket/${ticket._id || ticket.id}`}
                    style={{ textDecoration: 'none' }}
                  >
                    <CardContent sx={{ color: 'white' }}>
                      <Typography variant="h6" gutterBottom fontWeight={600}>
                        {ticket.title}
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ color: '#adb5bd' }}>
                        {ticket.description}
                      </Typography>
                    </CardContent>
                  </Card>
                ))
              }
            </Paper>
          </Grid>
          
          {/* Moderator/Admin Section */}
          {(isModerator || isAdmin) && (
            <Grid item xs={12} md={4}>
              <Paper 
                elevation={3} 
                sx={{ 
                  p: 4, 
                  borderRadius: 2,
                  backgroundColor: '#1a1f2c',
                  color: 'white'
                }}
              >
                <Typography variant="h4" gutterBottom fontWeight={500} sx={{ mb: 3 }}>
                  Assigned Tickets
                </Typography>
                
                <Tabs 
                  value={tabValue} 
                  onChange={(e, newValue) => setTabValue(newValue)} 
                  sx={{ mb: 2, borderBottom: '1px solid rgba(255,255,255,0.12)' }}
                >
                  <Tab label="Assigned to Me" sx={{ color: 'white' }} />
                  <Tab label="Unassigned" sx={{ color: 'white' }} />
                </Tabs>
                
                {loading && <CircularProgress sx={{ display: 'block', mx: 'auto', my: 3 }} />}
                
                {error && (
                  <Alert severity="error" sx={{ mb: 3 }}>
                    {error}
                  </Alert>
                )}
                
                <Grid container spacing={2}>
                  {(tabValue === 0 ? assignedTickets : unassignedTickets).length === 0 && !loading ? (
                    <Grid item xs={12}>
                      <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: 'text.secondary' }}>
                        No tickets found.
                      </Typography>
                    </Grid>
                  ) : (
                    (tabValue === 0 ? assignedTickets : unassignedTickets).map((ticket) => (
                      <Grid item xs={12} key={ticket._id || ticket.id}>
                        <Card 
                          sx={{ 
                            p: 2, 
                            mb: 2, 
                            backgroundColor: '#272e3f',
                            borderRadius: 2,
                            cursor: 'pointer',
                            position: 'relative',
                            overflow: 'visible',
                            '&:hover': {
                              boxShadow: '0 4px 20px rgba(0,0,0,0.25)',
                            },
                            transition: 'all 0.3s ease',
                          }}
                          component={Link}
                          to={`/ticket/${ticket._id || ticket.id}`}
                          style={{ textDecoration: 'none' }}
                        >
                          <CardContent sx={{ color: 'white', position: 'relative' }}>
                            <Typography variant="h6" gutterBottom fontWeight={600}>
                              {ticket.title}
                            </Typography>
                            <Typography variant="body2" color="text.secondary" sx={{ color: '#adb5bd' }}>
                              {ticket.description}
                            </Typography>
                            
                            {/* Badge for ticket status */}
                            <Badge 
                              badgeContent={ticket.status === 'urgent' ? '!' : undefined} 
                              color="error"
                              sx={{ 
                                position: 'absolute', 
                                top: 16, 
                                right: 16, 
                                '& .MuiBadge-dot': {
                                  width: 10,
                                  height: 10,
                                  borderRadius: '50%',
                                  bgcolor: ticket.status === 'urgent' ? 'error.main' : 'transparent',
                                }
                              }}
                            />
                          </CardContent>
                        </Card>
                      </Grid>
                    ))
                  }
                </Grid>
              </Paper>
            </Grid>
          )}
        </Grid>
      </Container>

      {/* Success Alert */}
      <Snackbar 
        open={showSuccessAlert} 
        autoHideDuration={6000} 
        onClose={() => setShowSuccessAlert(false)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert onClose={() => setShowSuccessAlert(false)} severity="success" variant="filled">
          {successMessage}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default Dashboard;
