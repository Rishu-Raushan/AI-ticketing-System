import React, { useEffect, useState } from "react";
import api, { updateTicketStatus } from "../api";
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
  CardHeader,
  Avatar,
  Menu,
  MenuItem,
  CardActions,
} from "@mui/material";
import SendIcon from "@mui/icons-material/Send";
import LogoutIcon from "@mui/icons-material/Logout";
import AdminPanelSettingsIcon from "@mui/icons-material/AdminPanelSettings";
import AssignmentIcon from "@mui/icons-material/Assignment";
import PendingActionsIcon from "@mui/icons-material/PendingActions";
import PersonIcon from "@mui/icons-material/Person";
import SupervisorAccountIcon from "@mui/icons-material/SupervisorAccount";
import CreateIcon from "@mui/icons-material/Create";
import VisibilityIcon from "@mui/icons-material/Visibility";

function TabPanel(props) {
  const { children, value, index, ...other } = props;
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`dashboard-tabpanel-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
    </div>
  );
}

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
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState("");

  // Role-based variables
  const isModerator = user?.is_moderator || user?.is_admin;
  const isAdmin = user?.is_admin;

  // Fetch tickets based on user role
  const fetchTickets = async () => {
    try {
      setLoading(true);
      console.log("[DEBUG] Fetching tickets...");
      console.log("[DEBUG] User:", user);
      
      // Check moderator status fresh each time
      const isCurrentUserModerator = user?.is_moderator || user?.is_admin;
      console.log("[DEBUG] isCurrentUserModerator:", isCurrentUserModerator);
      console.log("[DEBUG] Token:", token ? "Present" : "Missing");
      
      const res = await api.get("/tickets/search");
      setTickets(res.data);
      console.log("[DEBUG] Main tickets fetched:", res.data.length);
      
      // If moderator, also fetch assigned and unassigned tickets
      if (isCurrentUserModerator) {
        console.log("[DEBUG] User is moderator, fetching assigned tickets...");
        try {
          const assignedRes = await api.get("/tickets/assigned");
          console.log("[DEBUG] Assigned tickets response:", assignedRes.data.length);
          setAssignedTickets(assignedRes.data);
        } catch (err) {
          console.error("[DEBUG] Could not fetch assigned tickets:", err);
        }
        
        try {
          const unassignedRes = await api.get("/tickets/unassigned");
          console.log("[DEBUG] Unassigned tickets response:", unassignedRes.data.length);
          setUnassignedTickets(unassignedRes.data);
        } catch (err) {
          console.error("[DEBUG] Could not fetch unassigned tickets:", err);
        }
      } else {
        console.log("[DEBUG] User is not moderator, skipping assigned/unassigned fetch");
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
    if (token && user) {
      console.log("[DEBUG] Token and user available, fetching tickets...");
      fetchTickets();
    } else {
      console.log("[DEBUG] Waiting for token and user...", { token: !!token, user: !!user });
    }
  }, [token, user]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim() || !description.trim()) {
      setError("Please fill in both title and description");
      return;
    }

    try {
      setLoading(true);
      await api.post("/tickets/ai-create", { title, description });
      setTitle("");
      setDescription("");
      setSuccessMessage("Ticket created successfully! AI analysis in progress...");
      setShowSuccessAlert(true);
      fetchTickets();
    } catch (err) {
      setError("Failed to create ticket. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleStatusUpdate = async (ticketId, newStatus) => {
    try {
      await updateTicketStatus(ticketId, newStatus);
      setSnackbarMessage(`Ticket status updated to ${newStatus}`);
      setSnackbarOpen(true);
      
      // Refresh all ticket lists
      fetchTickets();
    } catch (err) {
      console.error("Error updating status:", err);
      setSnackbarMessage(`Failed to update status: ${err.response?.data?.detail || err.message}`);
      setSnackbarOpen(true);
    }
  };

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const getRoleInfo = () => {
    if (isAdmin) {
      return {
        title: "Administrator",
        color: "#f44336",
        icon: <AdminPanelSettingsIcon />,
        bgGradient: "linear-gradient(135deg, #f44336 0%, #d32f2f 100%)"
      };
    } else if (isModerator) {
      return {
        title: "Moderator",
        color: "#ff9800",
        icon: <SupervisorAccountIcon />,
        bgGradient: "linear-gradient(135deg, #ff9800 0%, #f57c00 100%)"
      };
    } else {
      return {
        title: "User",
        color: "#2196f3",
        icon: <PersonIcon />,
        bgGradient: "linear-gradient(135deg, #2196f3 0%, #1976d2 100%)"
      };
    }
  };

  const roleInfo = getRoleInfo();

  const renderTicketCard = (ticket, showAssigneeInfo = false) => (
    <Card 
      key={ticket._id || ticket.id} 
      sx={{ 
        mb: 2, 
        backgroundColor: '#272e3f',
        '&:hover': {
          boxShadow: '0 4px 20px rgba(0,0,0,0.25)',
          transform: 'translateY(-2px)',
        },
        transition: 'all 0.3s ease',
        borderRadius: 2,
        borderLeft: `4px solid ${roleInfo.color}`,
      }}
    >
      <CardContent sx={{ color: 'white' }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
          <Typography 
            variant="h6" 
            gutterBottom 
            fontWeight={600} 
            sx={{ 
              flex: 1, 
              cursor: 'pointer',
              '&:hover': { color: roleInfo.color }
            }}
            component={Link}
            to={`/ticket/${ticket._id || ticket.id}`}
            style={{ textDecoration: 'none', color: 'inherit' }}
          >
            {ticket.title}
          </Typography>
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
            {ticket.priority && (
              <Chip 
                label={ticket.priority} 
                size="small" 
                color={
                  ticket.priority === 'high' ? 'error' : 
                  ticket.priority === 'medium' ? 'warning' : 'default'
                }
              />
            )}
            {ticket.status && (
              <Chip 
                label={ticket.status} 
                size="small" 
                variant="outlined"
                sx={{ color: 'white', borderColor: 'white' }}
              />
            )}
          </Box>
        </Box>
        <Typography variant="body2" color="text.secondary" sx={{ color: '#adb5bd', mb: 2 }}>
          {ticket.description?.length > 100 
            ? `${ticket.description.substring(0, 100)}...` 
            : ticket.description}
        </Typography>
        {ticket.required_skills && ticket.required_skills.length > 0 && (
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 1 }}>
            {ticket.required_skills.map((skill, index) => (
              <Chip 
                key={index}
                label={skill}
                size="small"
                sx={{ 
                  backgroundColor: 'rgba(33, 150, 243, 0.1)', 
                  color: '#2196f3',
                  fontSize: '0.75rem'
                }}
              />
            ))}
          </Box>
        )}
        {showAssigneeInfo && ticket.assigned_to_username && (
          <Typography variant="caption" sx={{ color: '#adb5bd', fontStyle: 'italic' }}>
            Assigned to: {ticket.assigned_to_username}
          </Typography>
        )}
      </CardContent>
      
      {/* Quick Actions for Moderators */}
      {isModerator && (
        <CardActions sx={{ justifyContent: 'space-between', px: 2, pb: 2 }}>
          <Button
            component={Link}
            to={`/ticket/${ticket._id || ticket.id}`}
            variant="outlined"
            size="small"
            sx={{ color: 'white', borderColor: 'white' }}
          >
            View Details
          </Button>
          <Box sx={{ display: 'flex', gap: 1 }}>
            {ticket.status !== 'closed' && (
              <Button
                variant="contained"
                size="small"
                color="success"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  handleStatusUpdate(ticket._id || ticket.id, 'closed');
                }}
              >
                Close
              </Button>
            )}
            {ticket.status === 'open' && (
              <Button
                variant="contained"
                size="small"
                color="warning"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  handleStatusUpdate(ticket._id || ticket.id, 'in_progress');
                }}
              >
                Start Work
              </Button>
            )}
            {ticket.status === 'closed' && (
              <Button
                variant="outlined"
                size="small"
                color="info"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  handleStatusUpdate(ticket._id || ticket.id, 'open');
                }}
              >
                Reopen
              </Button>
            )}
          </Box>
        </CardActions>
      )}
    </Card>
  );

  return (
    <Box sx={{ 
      minHeight: '100vh', 
      backgroundColor: '#0a0e1a',
      display: 'flex',
      flexDirection: 'column'
    }}>
      {/* Enhanced Header */}
      <AppBar position="static" sx={{ 
        backgroundColor: '#1a1f2c',
        background: roleInfo.bgGradient,
        boxShadow: '0 4px 20px rgba(0,0,0,0.3)'
      }}>
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
            Ticket AI
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            {/* Role Badge */}
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Avatar sx={{ 
                bgcolor: 'rgba(255,255,255,0.2)', 
                width: 32, 
                height: 32 
              }}>
                {roleInfo.icon}
              </Avatar>
              <Box>
                <Typography variant="subtitle2" sx={{ fontWeight: 'bold', lineHeight: 1 }}>
                  {user?.username || 'User'}
                </Typography>
                <Typography variant="caption" sx={{ opacity: 0.9, lineHeight: 1 }}>
                  {roleInfo.title}
                </Typography>
              </Box>
            </Box>
            
            {/* Admin Panel Access */}
            {isAdmin && (
              <IconButton 
                color="inherit" 
                component={Link} 
                to="/admin"
                sx={{ 
                  mr: 1,
                  backgroundColor: 'rgba(255,255,255,0.1)',
                  '&:hover': { backgroundColor: 'rgba(255,255,255,0.2)' }
                }}
                title="Admin Dashboard"
              >
                <AdminPanelSettingsIcon />
              </IconButton>
            )}
            
            <Button 
              color="inherit" 
              onClick={logout} 
              endIcon={<LogoutIcon />}
              sx={{ 
                backgroundColor: 'rgba(255,255,255,0.1)',
                '&:hover': { backgroundColor: 'rgba(255,255,255,0.2)' }
              }}
            >
              Logout
            </Button>
          </Box>
        </Toolbar>
      </AppBar>

      {/* Main Content */}
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4, flexGrow: 1 }}>
        {/* Stats Cards for Moderators */}
        {isModerator && (
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} md={4}>
              <Card sx={{ backgroundColor: '#1a1f2c', color: 'white' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <Box>
                      <Typography color="text.secondary" gutterBottom>
                        Total Tickets
                      </Typography>
                      <Typography variant="h4" component="div">
                        {tickets.length}
                      </Typography>
                    </Box>
                    <VisibilityIcon sx={{ fontSize: 40, color: '#2196f3' }} />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card sx={{ backgroundColor: '#1a1f2c', color: 'white' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <Box>
                      <Typography color="text.secondary" gutterBottom>
                        Assigned to Me
                      </Typography>
                      <Typography variant="h4" component="div">
                        {assignedTickets.length}
                      </Typography>
                    </Box>
                    <AssignmentIcon sx={{ fontSize: 40, color: '#ff9800' }} />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card sx={{ backgroundColor: '#1a1f2c', color: 'white' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <Box>
                      <Typography color="text.secondary" gutterBottom>
                        Unassigned
                      </Typography>
                      <Typography variant="h4" component="div">
                        {unassignedTickets.length}
                      </Typography>
                    </Box>
                    <PendingActionsIcon sx={{ fontSize: 40, color: '#f44336' }} />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        )}

        {/* Create Ticket Section */}
        <Paper 
          elevation={3} 
          sx={{ 
            p: 4, 
            mb: 4, 
            borderRadius: 2,
            backgroundColor: '#1a1f2c',
            color: 'white',
            border: `2px solid ${roleInfo.color}`,
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 3 }}>
            <CreateIcon sx={{ color: roleInfo.color }} />
            <Typography variant="h4" gutterBottom fontWeight={500}>
              Create New Ticket
            </Typography>
          </Box>
          
          <form onSubmit={handleSubmit}>
            <TextField
              label="Ticket Title"
              fullWidth
              margin="normal"
              variant="outlined"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              sx={{
                '& .MuiOutlinedInput-root': {
                  backgroundColor: '#272e3f',
                  color: 'white',
                  '& fieldset': { borderColor: '#3f4a5a' },
                  '&:hover fieldset': { borderColor: roleInfo.color },
                  '&.Mui-focused fieldset': { borderColor: roleInfo.color },
                },
                '& .MuiInputLabel-root': { color: '#adb5bd' },
                '& .MuiInputLabel-root.Mui-focused': { color: roleInfo.color },
              }}
            />
            <TextField
              label="Description"
              fullWidth
              multiline
              rows={4}
              margin="normal"
              variant="outlined"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              sx={{
                '& .MuiOutlinedInput-root': {
                  backgroundColor: '#272e3f',
                  color: 'white',
                  '& fieldset': { borderColor: '#3f4a5a' },
                  '&:hover fieldset': { borderColor: roleInfo.color },
                  '&.Mui-focused fieldset': { borderColor: roleInfo.color },
                },
                '& .MuiInputLabel-root': { color: '#adb5bd' },
                '& .MuiInputLabel-root.Mui-focused': { color: roleInfo.color },
              }}
            />
            <Button
              type="submit"
              variant="contained"
              disabled={loading}
              endIcon={loading ? <CircularProgress size={20} /> : <SendIcon />}
              sx={{ 
                mt: 2,
                backgroundColor: roleInfo.color,
                '&:hover': { 
                  backgroundColor: roleInfo.color,
                  filter: 'brightness(0.9)'
                }
              }}
            >
              {loading ? "Creating..." : "Create Ticket with AI"}
            </Button>
          </form>
        </Paper>

        {/* Tickets Section */}
        <Paper 
          elevation={3} 
          sx={{ 
            p: 4, 
            borderRadius: 2,
            backgroundColor: '#1a1f2c',
            color: 'white'
          }}
        >
          {isModerator ? (
            <>
              {/* Tabs for Moderators */}
              <Tabs 
                value={tabValue} 
                onChange={handleTabChange}
                sx={{
                  '& .MuiTab-root': { color: '#adb5bd' },
                  '& .MuiTab-root.Mui-selected': { color: roleInfo.color },
                  '& .MuiTabs-indicator': { backgroundColor: roleInfo.color },
                  mb: 3
                }}
              >
                <Tab 
                  label={`All Tickets (${tickets.length})`} 
                  icon={<VisibilityIcon />}
                  iconPosition="start"
                />
                <Tab 
                  label={`My Assigned (${assignedTickets.length})`} 
                  icon={<AssignmentIcon />}
                  iconPosition="start"
                />
                <Tab 
                  label={`Unassigned (${unassignedTickets.length})`} 
                  icon={<PendingActionsIcon />}
                  iconPosition="start"
                />
              </Tabs>

              <TabPanel value={tabValue} index={0}>
                <Typography variant="h5" gutterBottom fontWeight={500}>
                  All Tickets
                </Typography>
                {loading && <CircularProgress sx={{ display: 'block', mx: 'auto', my: 3 }} />}
                {tickets.length === 0 && !loading ? (
                  <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: 'text.secondary' }}>
                    No tickets found.
                  </Typography>
                ) : (
                  tickets.map((ticket) => renderTicketCard(ticket, true))
                )}
              </TabPanel>

              <TabPanel value={tabValue} index={1}>
                <Typography variant="h5" gutterBottom fontWeight={500}>
                  My Assigned Tickets
                </Typography>
                {assignedTickets.length === 0 ? (
                  <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: 'text.secondary' }}>
                    No tickets assigned to you yet.
                  </Typography>
                ) : (
                  assignedTickets.map((ticket) => renderTicketCard(ticket))
                )}
              </TabPanel>

              <TabPanel value={tabValue} index={2}>
                <Typography variant="h5" gutterBottom fontWeight={500}>
                  Unassigned Tickets
                </Typography>
                {unassignedTickets.length === 0 ? (
                  <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: 'text.secondary' }}>
                    All tickets are assigned!
                  </Typography>
                ) : (
                  unassignedTickets.map((ticket) => renderTicketCard(ticket))
                )}
              </TabPanel>
            </>
          ) : (
            <>
              {/* Simple view for regular users */}
              <Typography variant="h4" gutterBottom fontWeight={500} sx={{ mb: 3 }}>
                My Tickets ({tickets.length})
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
                tickets.map((ticket) => renderTicketCard(ticket))
              )}
            </>
          )}
        </Paper>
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

      {/* Status Update Snackbar */}
      <Snackbar
        open={snackbarOpen}
        autoHideDuration={6000}
        onClose={() => setSnackbarOpen(false)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert onClose={() => setSnackbarOpen(false)} severity="info" variant="filled">
          {snackbarMessage}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default Dashboard;
