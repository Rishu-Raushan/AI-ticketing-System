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
  CardHeader,
  Avatar,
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

// Add CSS animations
const styles = `
  @keyframes pulse {
    0%, 100% {
      opacity: 1;
    }
    50% {
      opacity: 0.3;
    }
  }
`;

// Inject styles
if (typeof document !== 'undefined') {
  const styleSheet = document.createElement("style");
  styleSheet.innerText = styles;
  document.head.appendChild(styleSheet);
}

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

  // Role-based variables
  const isModerator = user?.is_moderator || user?.is_admin;
  const isAdmin = user?.is_admin;

  // Debug logging for user state
  useEffect(() => {
    console.log('👤 Dashboard user state changed:');
    console.log('   - user object:', user);
    console.log('   - is_moderator:', user?.is_moderator);
    console.log('   - is_admin:', user?.is_admin);
    console.log('   - computed isModerator:', isModerator);
    console.log('   - computed isAdmin:', isAdmin);
  }, [user, isModerator, isAdmin]);

  // Fetch tickets based on user role
  const fetchTickets = async () => {
    try {
      console.log('🔍 fetchTickets called - user:', user);
      console.log('🔍 isModerator:', isModerator, 'isAdmin:', isAdmin);
      
      setLoading(true);
      
      // Try to fetch all tickets, but don't let this failure prevent fetching assigned tickets
      try {
        const res = await api.get("/tickets/");
        setTickets(res.data);
        console.log('📋 Total tickets fetched:', res.data.length);
      } catch (searchErr) {
        console.log("⚠️ Could not fetch tickets:", searchErr);
        console.log("⚠️ Tickets error details:", searchErr.response?.data);
        // Set empty array if search fails
        setTickets([]);
      }
      
      // If moderator, also fetch assigned and unassigned tickets
      if (isModerator) {
        console.log('👨‍💼 User is moderator, fetching assigned tickets...');
        try {
          const assignedRes = await api.get("/tickets/assigned");
          setAssignedTickets(assignedRes.data);
          console.log('✅ Assigned tickets fetched:', assignedRes.data.length);
          console.log('📝 Assigned tickets:', assignedRes.data.map(t => t.title));
        } catch (err) {
          console.log("❌ Could not fetch assigned tickets:", err);
          console.log("❌ Assigned tickets error details:", err.response?.data);
        }
        
        try {
          const unassignedRes = await api.get("/tickets/unassigned");
          setUnassignedTickets(unassignedRes.data);
          console.log('📋 Unassigned tickets fetched:', unassignedRes.data.length);
        } catch (err) {
          console.log("❌ Could not fetch unassigned tickets:", err);
          console.log("❌ Unassigned tickets error details:", err.response?.data);
        }
      } else {
        console.log('👤 User is not moderator, skipping assigned/unassigned tickets fetch');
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
    console.log('🚀 useEffect triggered - token:', !!token, 'user:', user?.username, 'is_moderator:', user?.is_moderator);
    if (token && user) {
      fetchTickets();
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

  const renderTicketCard = (ticket, showAssigneeInfo = false) => {
    // Dynamic color based on priority
    const getPriorityColor = () => {
      switch(ticket.priority) {
        case 'high': return '#dc2626';
        case 'medium': return '#ea580c';
        case 'low': return '#16a34a';
        default: return '#2563eb';
      }
    };

    // Status color coding
    const getStatusColor = () => {
      switch(ticket.status) {
        case 'open': return '#2563eb';
        case 'in_progress': return '#ea580c';
        case 'closed': return '#16a34a';
        case 'pending': return '#6b7280';
        default: return '#2563eb';
      }
    };

    const priorityColor = getPriorityColor();
    const statusColor = getStatusColor();

    return (
      <Card 
        key={ticket._id || ticket.id} 
        sx={{ 
          mb: 6, // Much more space between cards
          background: '#3b82f6', // Light blue background
          border: '1px solid #2563eb',
          borderRadius: 4,
          overflow: 'hidden',
          position: 'relative',
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -1px rgba(0, 0, 0, 0.2)',
          '&:hover': {
            boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 10px 10px -5px rgba(0, 0, 0, 0.2)',
            transform: 'translateY(-6px)',
            borderColor: priorityColor,
            borderWidth: '2px',
          },
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          cursor: 'pointer',
          // Left border for priority indication
          borderLeft: `6px solid ${priorityColor}`,
        }}
        component={Link}
        to={`/ticket/${ticket._id || ticket.id}`}
        style={{ textDecoration: 'none' }}
      >
        <CardContent sx={{ p: 4 }}>
          {/* Single unified content section */}
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 3 }}>
            <Box sx={{ flex: 1, mr: 3 }}>
              <Typography 
                variant="h5" 
                sx={{ 
                  color: '#ffffff',
                  fontWeight: 700,
                  fontSize: '1.5rem',
                  lineHeight: 1.2,
                  mb: 2
                }}
              >
                {ticket.title}
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 3, mb: 3 }}>
                <Typography 
                  variant="body2" 
                  sx={{ 
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '0.875rem',
                    backgroundColor: '#1e40af',
                    padding: '6px 12px',
                    borderRadius: '20px'
                  }}
                >
                  🎫 #{ticket._id?.slice(-6) || ticket.id?.slice(-6) || 'N/A'}
                </Typography>
                {ticket.created_at && (
                  <Typography 
                    variant="body2" 
                    sx={{ 
                      color: '#ffffff',
                      fontWeight: 500,
                      fontSize: '0.875rem',
                      backgroundColor: '#1e40af',
                      padding: '6px 12px',
                      borderRadius: '20px'
                    }}
                  >
                    📅 {new Date(ticket.created_at).toLocaleDateString()}
                  </Typography>
                )}
              </Box>
            </Box>
            
            {/* Status and Priority Badges */}
            <Box sx={{ display: 'flex', gap: 2, flexDirection: 'column', alignItems: 'flex-end' }}>
              {ticket.status && (
                <Chip 
                  label={ticket.status.replace('_', ' ').toUpperCase()} 
                  size="medium" 
                  sx={{
                    backgroundColor: statusColor,
                    color: 'white',
                    fontWeight: 700,
                    fontSize: '0.875rem',
                    height: '36px',
                    minWidth: '120px',
                    boxShadow: `0 4px 12px ${statusColor}30`,
                    '&:hover': {
                      backgroundColor: statusColor,
                      filter: 'brightness(1.1)'
                    }
                  }}
                />
              )}
              {ticket.priority && (
                <Chip 
                  label={`${ticket.priority.toUpperCase()} PRIORITY`}
                  size="medium" 
                  sx={{
                    backgroundColor: priorityColor,
                    color: 'white',
                    fontWeight: 700,
                    fontSize: '0.875rem',
                    height: '36px',
                    minWidth: '120px',
                    boxShadow: `0 4px 12px ${priorityColor}30`,
                    '&:hover': {
                      backgroundColor: priorityColor,
                      filter: 'brightness(1.1)'
                    }
                  }}
                />
              )}
            </Box>
          </Box>

          {/* Description */}
          <Typography 
            variant="body1" 
            sx={{ 
              color: '#ffffff',
              lineHeight: 1.7,
              fontSize: '1rem',
              fontWeight: 400,
              textAlign: 'justify',
              mb: 3
            }}
          >
            {ticket.description?.length > 180 
              ? `${ticket.description.substring(0, 180)}...` 
              : ticket.description || 'No description provided'}
          </Typography>

          {/* Skills Section */}
          {ticket.required_skills && ticket.required_skills.length > 0 && (
            <Box sx={{ mb: 3 }}>
              <Typography 
                variant="h6" 
                sx={{ 
                  color: '#ffffff',
                  fontWeight: 600,
                  mb: 2,
                  fontSize: '1rem',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 2
                }}
              >
                🛠️ REQUIRED SKILLS
              </Typography>
              <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
                {ticket.required_skills.slice(0, 6).map((skill, index) => (
                  <Chip 
                    key={index}
                    label={skill}
                    size="medium"
                    sx={{ 
                      backgroundColor: '#1e40af',
                      color: '#ffffff',
                      fontWeight: 600,
                      fontSize: '0.875rem',
                      height: '32px',
                      borderRadius: '16px',
                      '&:hover': {
                        backgroundColor: '#1d4ed8',
                        transform: 'translateY(-1px)'
                      },
                      transition: 'all 0.2s ease'
                    }}
                  />
                ))}
                {ticket.required_skills.length > 6 && (
                  <Chip 
                    label={`+${ticket.required_skills.length - 6} more`}
                    size="medium"
                    sx={{ 
                      backgroundColor: '#1e40af',
                      color: '#ffffff',
                      fontWeight: 600,
                      fontSize: '0.875rem',
                      height: '32px',
                      borderRadius: '16px'
                    }}
                  />
                )}
              </Box>
            </Box>
          )}

          {/* Footer Section */}
          <Box sx={{ 
            display: 'flex', 
            justifyContent: 'space-between', 
            alignItems: 'center',
            pt: 2,
            borderTop: '1px solid #2563eb'
          }}>
            {showAssigneeInfo && ticket.assigned_to_username ? (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 3 }}>
                <Avatar 
                  sx={{ 
                    width: 40, 
                    height: 40, 
                    backgroundColor: '#4a5568',
                    fontSize: '1.125rem',
                    fontWeight: 'bold',
                    color: '#ffffff'
                  }}
                >
                  {ticket.assigned_to_username.charAt(0).toUpperCase()}
                </Avatar>
                <Box>
                  <Typography 
                    variant="body1" 
                    sx={{ 
                      color: '#ffffff',
                      fontWeight: 600,
                      fontSize: '0.95rem'
                    }}
                  >
                    Assigned to
                  </Typography>
                  <Typography 
                    variant="body2" 
                    sx={{ 
                      color: '#cbd5e1',
                      fontWeight: 500
                    }}
                  >
                    {ticket.assigned_to_username}
                  </Typography>
                </Box>
              </Box>
            ) : (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 3 }}>
                <Avatar 
                  sx={{ 
                    width: 40, 
                    height: 40, 
                    backgroundColor: '#4a5568',
                    fontSize: '1.125rem',
                    fontWeight: 'bold',
                    color: '#ffffff'
                  }}
                >
                  📝
                </Avatar>
                <Box>
                  <Typography 
                    variant="body1" 
                    sx={{ 
                      color: '#ffffff',
                      fontWeight: 600,
                      fontSize: '0.95rem'
                    }}
                  >
                    Your Ticket
                  </Typography>
                  <Typography 
                    variant="body2" 
                    sx={{ 
                      color: '#cbd5e1',
                      fontWeight: 500
                    }}
                  >
                    {ticket.created_by_username || 'Created by you'}
                  </Typography>
                </Box>
              </Box>
            )}
            
            <Box sx={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: 2,
              backgroundColor: '#4a5568',
              padding: '12px 20px',
              borderRadius: '25px'
            }}>
              <Typography 
                variant="body1" 
                sx={{ 
                  color: '#ffffff',
                  fontWeight: 600,
                  fontSize: '0.9rem'
                }}
              >
                👆 Click to view details
              </Typography>
              <Box sx={{ 
                width: 12, 
                height: 12, 
                borderRadius: '50%', 
                backgroundColor: priorityColor,
                animation: 'pulse 2s infinite',
                boxShadow: `0 0 16px ${priorityColor}60`
              }} />
            </Box>
          </Box>
        </CardContent>
      </Card>
    );
  };    return (
      <Box sx={{ 
        minHeight: '100vh', 
        background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%)',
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
      <Container maxWidth="lg" sx={{ mt: 4, mb: 6, flexGrow: 1 }}>
        {/* Stats Cards for Moderators */}
        {isModerator && (
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} md={4}>
              <Card sx={{ backgroundColor: '#1e293b', color: '#f1f5f9', border: '1px solid #475569', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.3)' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <Box>
                      <Typography color="#cbd5e1" gutterBottom>
                        Total Tickets
                      </Typography>
                      <Typography variant="h4" component="div" sx={{ color: '#f1f5f9' }}>
                        {tickets.length}
                      </Typography>
                    </Box>
                    <VisibilityIcon sx={{ fontSize: 40, color: '#2563eb' }} />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card sx={{ backgroundColor: '#1e293b', color: '#f1f5f9', border: '1px solid #475569', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.3)' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <Box>
                      <Typography color="#cbd5e1" gutterBottom>
                        Assigned to Me
                      </Typography>
                      <Typography variant="h4" component="div" sx={{ color: '#f1f5f9' }}>
                        {assignedTickets.length}
                      </Typography>
                    </Box>
                    <AssignmentIcon sx={{ fontSize: 40, color: '#ea580c' }} />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card sx={{ backgroundColor: '#1e293b', color: '#f1f5f9', border: '1px solid #475569', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.3)' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <Box>
                      <Typography color="#cbd5e1" gutterBottom>
                        Unassigned
                      </Typography>
                      <Typography variant="h4" component="div" sx={{ color: '#f1f5f9' }}>
                        {unassignedTickets.length}
                      </Typography>
                    </Box>
                    <PendingActionsIcon sx={{ fontSize: 40, color: '#dc2626' }} />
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
            borderRadius: 3,
            backgroundColor: '#1e293b',
            color: '#f1f5f9',
            border: '1px solid #475569',
            boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.3)'
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 3 }}>
            <CreateIcon sx={{ color: roleInfo.color, fontSize: 28 }} />
            <Typography variant="h4" gutterBottom fontWeight={600} sx={{ color: '#ffffff', mb: 0 }}>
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
                  backgroundColor: '#374151',
                  color: '#f1f5f9',
                  '& fieldset': { borderColor: '#6b7280' },
                  '&:hover fieldset': { borderColor: roleInfo.color },
                  '&.Mui-focused fieldset': { borderColor: roleInfo.color },
                },
                '& .MuiInputLabel-root': { color: '#cbd5e1' },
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
                  backgroundColor: '#374151',
                  color: '#f1f5f9',
                  '& fieldset': { borderColor: '#6b7280' },
                  '&:hover fieldset': { borderColor: roleInfo.color },
                  '&.Mui-focused fieldset': { borderColor: roleInfo.color },
                },
                '& .MuiInputLabel-root': { color: '#cbd5e1' },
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
            borderRadius: 3,
            background: '#111827',
            border: '1px solid #374151',
            color: '#f1f5f9',
            boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -2px rgba(0, 0, 0, 0.2)'
          }}
        >
          {isModerator ? (
            <>
              {/* Tabs for Moderators */}
              <Tabs 
                value={tabValue} 
                onChange={handleTabChange}
                sx={{
                  '& .MuiTab-root': { color: '#cbd5e1' },
                  '& .MuiTab-root.Mui-selected': { color: roleInfo.color },
                  '& .MuiTabs-indicator': { backgroundColor: roleInfo.color },
                  mb: 3,
                  borderBottom: '1px solid #374151'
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
                <Typography variant="h5" gutterBottom fontWeight={500} sx={{ color: '#f1f5f9' }}>
                  All Tickets
                </Typography>
                {loading && <CircularProgress sx={{ display: 'block', mx: 'auto', my: 3 }} />}
                {tickets.length === 0 && !loading ? (
                  <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: '#cbd5e1' }}>
                    No tickets found.
                  </Typography>
                ) : (
                  tickets.map((ticket) => renderTicketCard(ticket, true))
                )}
              </TabPanel>

              <TabPanel value={tabValue} index={1}>
                <Typography variant="h5" gutterBottom fontWeight={500} sx={{ color: '#f1f5f9' }}>
                  My Assigned Tickets
                </Typography>
                {assignedTickets.length === 0 ? (
                  <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: '#cbd5e1' }}>
                    No tickets assigned to you yet.
                  </Typography>
                ) : (
                  assignedTickets.map((ticket) => renderTicketCard(ticket))
                )}
              </TabPanel>

              <TabPanel value={tabValue} index={2}>
                <Typography variant="h5" gutterBottom fontWeight={500} sx={{ color: '#f1f5f9' }}>
                  Unassigned Tickets
                </Typography>
                {unassignedTickets.length === 0 ? (
                  <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: '#cbd5e1' }}>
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
              <Typography variant="h4" gutterBottom fontWeight={500} sx={{ mb: 3, color: '#f1f5f9' }}>
                My Tickets ({tickets.length})
              </Typography>
              
              {loading && <CircularProgress sx={{ display: 'block', mx: 'auto', my: 3 }} />}
              
              {error && (
                <Alert severity="error" sx={{ mb: 3 }}>
                  {error}
                </Alert>
              )}
              
              {tickets.length === 0 && !loading ? (
                <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: '#cbd5e1' }}>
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
    </Box>
  );
}

export default Dashboard;
