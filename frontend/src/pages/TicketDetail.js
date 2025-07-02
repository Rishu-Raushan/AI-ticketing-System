import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api, { updateTicketStatus } from "../api";
import { useAuth } from "../auth";
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Container,
  Card,
  CardContent,
  Chip,
  Divider,
  List,
  ListItem,
  ListItemText,
  Grid,
  Alert,
  CircularProgress,
  AppBar,
  Toolbar,
  IconButton,
  Avatar,
  Stack,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Snackbar,
} from "@mui/material";
import {
  ArrowBack,
  Person,
  Schedule,
  PriorityHigh,
  Assignment,
  Comment,
  AttachFile,
  Send,
  Download,
  Email,
  AccountCircle,
  Edit,
} from "@mui/icons-material";
import ReactMarkdown from "react-markdown";

function TicketDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { token, user } = useAuth();
  const [ticket, setTicket] = useState(null);
  const [loading, setLoading] = useState(true);
  const [comments, setComments] = useState([]);
  const [comment, setComment] = useState("");
  const [error, setError] = useState("");
  const [attachments, setAttachments] = useState([]);
  const [file, setFile] = useState(null);
  const [statusDialogOpen, setStatusDialogOpen] = useState(false);
  const [newStatus, setNewStatus] = useState("");
  const [statusUpdateLoading, setStatusUpdateLoading] = useState(false);
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState("");

  const fetchTicket = async () => {
    try {
      setLoading(true);
      setError("");
      console.log(`[DEBUG] Fetching ticket with ID: ${id}`);
      
      const response = await api.get(`/tickets/${id}`);
      console.log(`[DEBUG] Ticket response:`, response.data);
      
      setTicket(response.data);
    } catch (err) {
      console.error("Failed to fetch ticket:", err);
      console.error("Error response:", err.response?.data);
      console.error("Error status:", err.response?.status);
      
      if (err.response?.status === 404) {
        setError("Ticket not found. It may have been deleted or you don't have permission to view it.");
      } else if (err.response?.status === 403) {
        setError("You don't have permission to view this ticket.");
      } else {
        setError(`Failed to fetch ticket details: ${err.response?.data?.detail || err.message}`);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTicket();
    
    // Fetch comments
    api
      .get(`/tickets/${id}/comments`)
      .then((res) => setComments(res.data))
      .catch((err) => console.error("Failed to fetch comments:", err));
    
    // Fetch attachments
    api
      .get(`/files/ticket/${id}`)
      .then((res) => setAttachments(res.data))
      .catch((err) => console.error("Failed to fetch attachments:", err));
  }, [id, token]);

  const handleComment = async (e) => {
    e.preventDefault();
    setError("");
    
    if (!comment.trim()) {
      setError("Comment cannot be empty");
      return;
    }
    
    try {
      console.log("Adding comment:", comment);
      // Send comment as raw string content (not JSON-wrapped)
      await api.post(`/tickets/${id}/comment`, comment, {
        headers: {
          'Content-Type': 'application/json',
        }
      });
      
      console.log("Comment added successfully");
      setComment("");
      
      // Refresh comments
      const res = await api.get(`/tickets/${id}/comments`);
      setComments(res.data);
    } catch (err) {
      console.error("Error adding comment:", err);
      console.error("Response data:", err.response?.data);
      console.error("Response status:", err.response?.status);
      setError(`Failed to add comment: ${err.response?.data?.detail || err.message || 'Network Error'}`);
    }
  };

  const handleFileUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    try {
      const formData = new FormData();
      formData.append("file", file);
      await api.post(`/files/upload/${id}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setFile(null);
      const res = await api.get(`/files/ticket/${id}`);
      setAttachments(res.data);
    } catch (err) {
      console.error("Error uploading file:", err);
      setError("Failed to upload file");
    }
  };

  const handleStatusUpdate = async () => {
    setStatusUpdateLoading(true);
    setError("");
    
    try {
      console.log("Updating status to:", newStatus);
      await updateTicketStatus(id, newStatus);
      setSnackbarMessage("Status updated successfully");
      setSnackbarOpen(true);
      
      // Refresh ticket details
      await fetchTicket();
    } catch (err) {
      console.error("Error updating status:", err);
      setError(`Failed to update status: ${err.response?.data?.detail || err.message}`);
    } finally {
      setStatusUpdateLoading(false);
      setStatusDialogOpen(false);
    }
  };

  const openStatusDialog = () => {
    setNewStatus(ticket?.status || 'open');
    setStatusDialogOpen(true);
  };

  const getPriorityColor = (priority) => {
    switch (priority?.toLowerCase()) {
      case 'critical': return 'error';
      case 'high': return 'warning';
      case 'medium': return 'info';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'open': return 'error';
      case 'in_progress': return 'warning';
      case 'closed': return 'success';
      default: return 'default';
    }
  };

  if (loading) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, textAlign: 'center' }}>
        <CircularProgress />
        <Typography variant="h6" sx={{ mt: 2 }}>
          Loading ticket details...
        </Typography>
      </Container>
    );
  }

  if (!ticket) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, textAlign: 'center' }}>
        <Typography variant="h6" color="error">
          Ticket not found
        </Typography>
      </Container>
    );
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      {/* Header with Back Button */}
      <AppBar position="static" elevation={0} sx={{ bgcolor: 'background.paper', borderBottom: 1, borderColor: 'divider' }}>
        <Toolbar>
          <IconButton
            edge="start"
            color="inherit"
            aria-label="back"
            onClick={() => navigate('/dashboard')}
            sx={{ mr: 2, color: 'text.primary' }}
          >
            <ArrowBack />
          </IconButton>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1, color: 'text.primary' }}>
            Ticket Details
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 3, mb: 4 }}>
        <Grid container spacing={3}>
          {/* Main Ticket Content */}
          <Grid item xs={12} lg={8}>
            <Paper elevation={3} sx={{ p: 4, mb: 3 }}>
              {/* Ticket Title */}
              <Typography variant="h4" component="h1" gutterBottom sx={{ fontWeight: 'bold', color: 'primary.main' }}>
                {ticket.title}
              </Typography>

              {/* Status and Priority Chips */}
              <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 3 }}>
                {ticket.status && (
                  <Chip
                    label={`Status: ${ticket.status}`}
                    color={getStatusColor(ticket.status)}
                    variant="outlined"
                    icon={<Assignment />}
                  />
                )}
                {ticket.priority && (
                  <Chip
                    label={`Priority: ${ticket.priority}`}
                    color={getPriorityColor(ticket.priority)}
                    variant="outlined"
                    icon={<PriorityHigh />}
                  />
                )}
                {/* Status Update Button for Moderators/Admins */}
                {(user?.is_moderator || user?.is_admin) && (
                  <Button
                    variant="outlined"
                    size="small"
                    startIcon={<Edit />}
                    onClick={openStatusDialog}
                    sx={{ ml: 2 }}
                  >
                    Update Status
                  </Button>
                )}
              </Stack>

              {/* Ticket Description */}
              <Typography variant="h6" gutterBottom sx={{ mt: 3, mb: 2 }}>
                Description
              </Typography>
              <Typography 
                variant="body1" 
                paragraph 
                sx={{ 
                  bgcolor: 'rgba(255, 255, 255, 0.05)', 
                  color: 'text.primary',
                  p: 2, 
                  borderRadius: 1,
                  border: '1px solid rgba(255, 255, 255, 0.1)'
                }}
              >
                {ticket.description}
              </Typography>

              {/* User Information - For Moderators/Admins Only */}
              {(user?.is_moderator || user?.is_admin) && ticket.owner_info && (
                <Box sx={{ mt: 3 }}>
                  <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', display: 'flex', alignItems: 'center' }}>
                    <AccountCircle sx={{ mr: 1 }} />
                    Ticket Requester Information
                  </Typography>
                  <Paper 
                    elevation={2} 
                    sx={{ 
                      p: 3, 
                      bgcolor: 'rgba(33, 150, 243, 0.1)',
                      border: '1px solid rgba(33, 150, 243, 0.3)',
                      borderRadius: 2,
                    }}
                  >
                    <Grid container spacing={2}>
                      <Grid item xs={12} md={6}>
                        <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                          <Person sx={{ mr: 1, color: 'primary.main' }} />
                          <Typography variant="body2" color="text.secondary">
                            Username:
                          </Typography>
                        </Box>
                        <Typography variant="body1" sx={{ fontWeight: 'medium', ml: 4 }}>
                          {ticket.owner_info.username}
                        </Typography>
                      </Grid>
                      <Grid item xs={12} md={6}>
                        <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                          <Email sx={{ mr: 1, color: 'primary.main' }} />
                          <Typography variant="body2" color="text.secondary">
                            Email:
                          </Typography>
                        </Box>
                        <Typography variant="body1" sx={{ fontWeight: 'medium', ml: 4 }}>
                          {ticket.owner_info.email}
                        </Typography>
                      </Grid>
                    </Grid>
                  </Paper>
                </Box>
              )}

              {/* AI-Generated Helpful Notes - Matching Reference Repository Style */}
              {ticket.ai_notes && (
                <Box sx={{ mt: 3 }}>
                  <Divider sx={{ my: 2 }} />
                  <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', display: 'flex', alignItems: 'center' }}>
                    🤖 Helpful Notes
                  </Typography>
                  <Paper 
                    elevation={2} 
                    sx={{ 
                      p: 3, 
                      bgcolor: 'background.default',
                      border: '1px solid',
                      borderColor: 'divider',
                      borderRadius: 2,
                      '& .markdown-content': {
                        '& h1, & h2, & h3': { color: 'text.primary', marginTop: 2, marginBottom: 1 },
                        '& p': { marginBottom: 1.5, lineHeight: 1.6 },
                        '& ul, & ol': { paddingLeft: 2 },
                        '& li': { marginBottom: 0.5 },
                        '& code': { 
                          bgcolor: 'action.hover', 
                          padding: '2px 4px', 
                          borderRadius: 1,
                          fontFamily: 'monospace'
                        }
                      }
                    }}
                  >
                    <div className="markdown-content">
                      <ReactMarkdown>{ticket.ai_notes}</ReactMarkdown>
                    </div>
                  </Paper>
                </Box>
              )}

              {/* Related Skills - Matching Reference Repository */}
              {ticket.required_skills?.length > 0 && (
                <Box sx={{ mt: 3 }}>
                  <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                    Related Skills
                  </Typography>
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                    {ticket.required_skills.map((skill, index) => (
                      <Chip
                        key={index}
                        label={skill}
                        color="secondary"
                        variant="filled"
                        size="small"
                        sx={{ fontWeight: 'medium' }}
                      />
                    ))}
                  </Box>
                </Box>
              )}
            </Paper>

            {/* Comments Section */}
            <Paper elevation={3} sx={{ p: 4, mb: 3 }}>
              <Typography variant="h6" gutterBottom>
                <Comment sx={{ mr: 1, verticalAlign: 'middle' }} />
                Comments ({comments.length})
              </Typography>
              
              {/* Expert Solutions Section - Show moderator/admin solutions first */}
              {comments.some(c => c.user_info?.is_moderator || c.user_info?.is_admin) && (
                <Box sx={{ mb: 4 }}>
                  <Typography variant="h6" gutterBottom sx={{ 
                    color: 'primary.main', 
                    fontWeight: 'bold',
                    display: 'flex',
                    alignItems: 'center',
                    mb: 3,
                    fontSize: '1.3rem'
                  }}>
                    🎯 Expert Solutions
                    <Chip 
                      label={comments.filter(c => c.user_info?.is_moderator || c.user_info?.is_admin).length}
                      size="small"
                      color="primary"
                      sx={{ ml: 2, fontWeight: 'bold' }}
                    />
                  </Typography>
                  
                  {comments
                    .filter(c => c.user_info?.is_moderator || c.user_info?.is_admin)
                    .map((c) => (
                      <Paper 
                        key={c._id} 
                        elevation={4}
                        sx={{ 
                          p: 3,
                          mb: 3,
                          bgcolor: 'rgba(76, 175, 80, 0.15)',
                          border: '2px solid rgba(76, 175, 80, 0.4)',
                          borderRadius: 3,
                          position: 'relative',
                          '&:hover': {
                            boxShadow: 6,
                            transform: 'translateY(-2px)',
                            transition: 'all 0.3s ease'
                          }
                        }}
                      >
                        {/* Expert Badge */}
                        <Box sx={{ 
                          position: 'absolute',
                          top: -10,
                          left: 20,
                          bgcolor: c.user_info?.is_admin ? 'error.main' : 'success.main',
                          color: 'white',
                          px: 2.5,
                          py: 0.8,
                          borderRadius: 2,
                          fontSize: '0.8rem',
                          fontWeight: 'bold',
                          boxShadow: 2,
                          display: 'flex',
                          alignItems: 'center',
                          gap: 0.5
                        }}>
                          {c.user_info?.is_admin ? '🛡️ ADMIN' : '⭐ EXPERT'}
                        </Box>
                        
                        {/* Solution Content */}
                        <Box sx={{ mt: 2 }}>
                          <Typography 
                            variant="body1" 
                            sx={{ 
                              lineHeight: 1.7,
                              mb: 3,
                              whiteSpace: 'pre-wrap',
                              fontWeight: 'medium',
                              fontSize: '1.05rem',
                              color: 'text.primary'
                            }}
                          >
                            {c.comment}
                          </Typography>
                          
                          {/* Expert Info Footer */}
                          <Box sx={{ 
                            display: 'flex', 
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            pt: 2.5,
                            borderTop: '1px solid rgba(76, 175, 80, 0.3)',
                            bgcolor: 'rgba(0, 0, 0, 0.1)',
                            borderRadius: 1,
                            p: 2,
                            mx: -1
                          }}>
                            <Box sx={{ display: 'flex', alignItems: 'center' }}>
                              <Avatar sx={{ 
                                mr: 2, 
                                bgcolor: c.user_info?.is_admin ? 'error.main' : 'success.main',
                                width: 40,
                                height: 40,
                                fontSize: '1.1rem',
                                fontWeight: 'bold'
                              }}>
                                {c.user_info?.username?.charAt(0).toUpperCase() || 'E'}
                              </Avatar>
                              <Box>
                                <Typography variant="body1" sx={{ 
                                  fontWeight: 'bold', 
                                  color: c.user_info?.is_admin ? 'error.main' : 'success.main',
                                  fontSize: '1rem'
                                }}>
                                  {c.user_info?.username || 'Expert'}
                                </Typography>
                                <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.85rem' }}>
                                  {c.user_info?.is_admin ? 'System Administrator' : 'Technical Expert & Moderator'}
                                </Typography>
                              </Box>
                            </Box>
                            <Box sx={{ textAlign: 'right' }}>
                              <Typography variant="body2" sx={{ fontWeight: 'medium', color: 'primary.main' }}>
                                Solution Provided
                              </Typography>
                              <Typography variant="caption" color="text.secondary">
                                {new Date(c.timestamp).toLocaleString()}
                              </Typography>
                            </Box>
                          </Box>
                        </Box>
                      </Paper>
                    ))
                  }
                  
                  <Divider sx={{ my: 4, borderColor: 'rgba(76, 175, 80, 0.3)', borderWidth: 2 }} />
                </Box>
              )}
              
              {/* Regular Comments Section */}
              <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
                Discussion ({comments.filter(c => !c.user_info?.is_moderator && !c.user_info?.is_admin).length})
              </Typography>
              
              {comments.filter(c => !c.user_info?.is_moderator && !c.user_info?.is_admin).length > 0 ? (
                <List>
                  {comments
                    .filter(c => !c.user_info?.is_moderator && !c.user_info?.is_admin)
                    .map((c) => (
                      <ListItem key={c._id} divider sx={{ alignItems: 'flex-start' }}>
                        <Avatar sx={{ mr: 2, mt: 1 }}>
                          {c.user_info?.username?.charAt(0).toUpperCase() || <Person />}
                        </Avatar>
                        <ListItemText
                          primary={
                            <Box>
                              <Typography variant="body1" sx={{ mb: 1, whiteSpace: 'pre-wrap' }}>
                                {c.comment}
                              </Typography>
                            </Box>
                          }
                          secondary={
                            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mt: 1 }}>
                              <Typography variant="body2" color="primary">
                                {c.user_info?.username || 'User'}
                              </Typography>
                              <Typography variant="caption" color="text.secondary">
                                {new Date(c.timestamp).toLocaleString()}
                              </Typography>
                            </Box>
                          }
                          sx={{ wordBreak: 'break-word' }}
                        />
                      </ListItem>
                    ))
                  }
                </List>
              ) : (
                <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
                  No discussion comments yet. Be the first to comment!
                </Typography>
              )}

              {/* Expert Solution Input - For Moderators/Admins Only */}
              {(user?.is_moderator || user?.is_admin) && (
                <Paper elevation={4} sx={{ p: 4, mb: 4, bgcolor: 'rgba(33, 150, 243, 0.08)', border: '2px solid rgba(33, 150, 243, 0.3)' }}>
                  <Typography variant="h6" gutterBottom sx={{ 
                    color: 'primary.main', 
                    fontWeight: 'bold',
                    display: 'flex',
                    alignItems: 'center',
                    mb: 3
                  }}>
                    🎯 Provide Expert Solution
                    <Chip 
                      label={user?.is_admin ? 'ADMIN' : 'MODERATOR'}
                      size="small"
                      color={user?.is_admin ? 'error' : 'success'}
                      sx={{ ml: 2, fontWeight: 'bold' }}
                    />
                  </Typography>
                  
                  <Alert severity="info" sx={{ mb: 3 }}>
                    <Typography variant="body2">
                      <strong>Expert Solution Guidelines:</strong> Provide comprehensive, professional solutions that will be prominently displayed to help resolve this ticket.
                    </Typography>
                  </Alert>

                  <Box component="form" onSubmit={handleComment}>
                    <TextField
                      fullWidth
                      multiline
                      rows={6}
                      variant="outlined"
                      label="Expert Solution"
                      placeholder="🎯 EXPERT SOLUTION:

1. **Root Cause**: Describe what's causing the issue
2. **Immediate Fix**: Step-by-step solution  
3. **Best Practices**: Recommendations for future
4. **Prevention**: How to avoid this issue

Your solution will be prominently displayed in the Expert Solutions section."
                      value={comment}
                      onChange={(e) => setComment(e.target.value)}
                      sx={{ 
                        mb: 3,
                        '& .MuiOutlinedInput-root': {
                          backgroundColor: 'rgba(30, 30, 30, 0.9)',
                          color: 'white',
                          fontSize: '1rem',
                          lineHeight: 1.6,
                          '& fieldset': { 
                            borderColor: 'rgba(33, 150, 243, 0.5)',
                            borderWidth: 2
                          },
                          '&:hover fieldset': { 
                            borderColor: 'rgba(33, 150, 243, 0.7)' 
                          },
                          '&.Mui-focused fieldset': { 
                            borderColor: 'primary.main',
                            borderWidth: 2
                          },
                        },
                        '& .MuiInputBase-input': {
                          color: 'white',
                        },
                        '& .MuiInputBase-input::placeholder': {
                          color: 'rgba(255, 255, 255, 0.7)',
                          opacity: 1,
                        },
                        '& .MuiInputLabel-root': {
                          color: 'primary.main',
                          fontWeight: 'medium'
                        }
                      }}
                    />
                    <Box sx={{ display: 'flex', gap: 2 }}>
                      <Button
                        type="submit"
                        variant="contained"
                        size="large"
                        startIcon={user?.is_admin ? <AccountCircle /> : <PriorityHigh />}
                        disabled={!comment.trim()}
                        sx={{ 
                          bgcolor: user?.is_admin ? 'error.main' : 'success.main',
                          '&:hover': {
                            bgcolor: user?.is_admin ? 'error.dark' : 'success.dark',
                          },
                          fontWeight: 'bold',
                          px: 4,
                          py: 1.5
                        }}
                      >
                        {user?.is_admin ? 'Provide Admin Solution' : 'Provide Expert Solution'}
                      </Button>
                      {comment.trim() && (
                        <Button
                          variant="outlined"
                          onClick={() => setComment('')}
                          sx={{ color: 'text.secondary' }}
                        >
                          Clear
                        </Button>
                      )}
                    </Box>

                    {error && (
                      <Alert severity="error" sx={{ mt: 2 }}>
                        {error}
                      </Alert>
                    )}
                  </Box>
                </Paper>
              )}

              {/* Regular Comment Input - For All Users */}
              <Paper elevation={3} sx={{ p: 4, mb: 3 }}>
                <Typography variant="h6" gutterBottom>
                  💬 Add Comment
                </Typography>
                
                {/* Only show regular comment form if not moderator/admin OR if they want to add a regular comment */}
                {!(user?.is_moderator || user?.is_admin) && (
                  <>
                    <Box component="form" onSubmit={handleComment} sx={{ mt: 2 }}>
                      <TextField
                        fullWidth
                        multiline
                        rows={3}
                        variant="outlined"
                        placeholder="Add a comment or ask a question..."
                        value={comment}
                        onChange={(e) => setComment(e.target.value)}
                        sx={{ 
                          mb: 2,
                          '& .MuiOutlinedInput-root': {
                            backgroundColor: 'rgba(255, 255, 255, 0.05)',
                            color: 'text.primary',
                            '& fieldset': { 
                              borderColor: 'rgba(255, 255, 255, 0.2)' 
                            },
                            '&:hover fieldset': { 
                              borderColor: 'rgba(255, 255, 255, 0.4)' 
                            },
                            '&.Mui-focused fieldset': { 
                              borderColor: 'primary.main' 
                            },
                          },
                          '& .MuiInputBase-input::placeholder': {
                            color: 'rgba(255, 255, 255, 0.5)',
                            opacity: 1,
                          },
                        }}
                      />
                      <Button
                        type="submit"
                        variant="contained"
                        startIcon={<Send />}
                        disabled={!comment.trim()}
                      >
                        Add Comment
                      </Button>
                    </Box>

                    {error && (
                      <Alert severity="error" sx={{ mt: 2 }}>
                        {error}
                      </Alert>
                    )}
                  </>
                )}
                
                {/* For moderators/admins, show option to add regular comment too */}
                {(user?.is_moderator || user?.is_admin) && (
                  <Alert severity="info" sx={{ mt: 2 }}>
                    <Typography variant="body2">
                      As a {user?.is_admin ? 'system administrator' : 'moderator'}, your solutions will be displayed in the Expert Solutions section above. 
                      Use the Expert Solution box for comprehensive solutions, or the regular comment section below for quick clarifications.
                    </Typography>
                  </Alert>
                )}
              </Paper>
            </Paper>

            {/* Attachments Section */}
            <Paper elevation={3} sx={{ p: 4 }}>
              <Typography variant="h6" gutterBottom>
                <AttachFile sx={{ mr: 1, verticalAlign: 'middle' }} />
                Attachments ({attachments.length})
              </Typography>
              
              {attachments.length > 0 ? (
                <List>
                  {attachments.map((a) => (
                    <ListItem key={a.filename} divider>
                      <ListItemText primary={a.original} />
                      <Button
                        variant="outlined"
                        size="small"
                        startIcon={<Download />}
                        href={`/api/files/download/${a.filename}`}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        Download
                      </Button>
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
                  No attachments
                </Typography>
              )}

              {/* File Upload Form */}
              <Box component="form" onSubmit={handleFileUpload} sx={{ mt: 3 }}>
                <input
                  type="file"
                  onChange={(e) => setFile(e.target.files[0])}
                  style={{ marginBottom: '16px' }}
                />
                <br />
                <Button
                  type="submit"
                  variant="outlined"
                  startIcon={<AttachFile />}
                  disabled={!file}
                >
                  Upload File
                </Button>
              </Box>
            </Paper>
          </Grid>

          {/* Sidebar with Metadata - Enhanced to Match Reference */}
          <Grid item xs={12} lg={4}>
            <Paper elevation={3} sx={{ p: 3, position: 'sticky', top: 20 }}>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold' }}>
                Metadata
              </Typography>
              <Divider sx={{ mb: 3 }} />
              
              {/* Status */}
              {ticket.status && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    <Assignment sx={{ mr: 1, verticalAlign: 'middle', fontSize: '1rem' }} />
                    Status
                  </Typography>
                  <Typography variant="body1" sx={{ fontWeight: 'medium' }}>
                    {ticket.status}
                  </Typography>
                </Box>
              )}

              {/* Priority */}
              {ticket.priority && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    <PriorityHigh sx={{ mr: 1, verticalAlign: 'middle', fontSize: '1rem' }} />
                    Priority
                  </Typography>
                  <Typography variant="body1" sx={{ fontWeight: 'medium' }}>
                    {ticket.priority}
                  </Typography>
                </Box>
              )}

              {/* Related Skills */}
              {ticket.required_skills?.length > 0 && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Related Skills
                  </Typography>
                  <Typography variant="body1" sx={{ fontWeight: 'medium' }}>
                    {ticket.required_skills.join(", ")}
                  </Typography>
                </Box>
              )}

              {/* Assigned To */}
              {ticket.assigned_to_id && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    <Person sx={{ mr: 1, verticalAlign: 'middle', fontSize: '1rem' }} />
                    Assigned To
                  </Typography>
                  <Typography variant="body1" sx={{ fontWeight: 'medium' }}>
                    {ticket.assigned_to?.email || ticket.assigned_to_id}
                  </Typography>
                </Box>
              )}

              {/* Created Date */}
              {ticket.created_at && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    <Schedule sx={{ mr: 1, verticalAlign: 'middle', fontSize: '1rem' }} />
                    Created At
                  </Typography>
                  <Typography variant="body1" sx={{ fontWeight: 'medium' }}>
                    {new Date(ticket.created_at).toLocaleString()}
                  </Typography>
                </Box>
              )}

              {/* Ticket Type */}
              {ticket.ticket_type && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Type
                  </Typography>
                  <Typography variant="body1" sx={{ fontWeight: 'medium' }}>
                    {ticket.ticket_type}
                  </Typography>
                </Box>
              )}
            </Paper>
          </Grid>
        </Grid>
      </Container>

      {/* Status Update Dialog */}
      <Dialog
        open={statusDialogOpen}
        onClose={() => setStatusDialogOpen(false)}
        aria-labelledby="status-update-dialog-title"
        aria-describedby="status-update-dialog-description"
      >
        <DialogTitle id="status-update-dialog-title">
          Update Ticket Status
        </DialogTitle>
        <DialogContent>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Current Status: <strong>{ticket.status}</strong>
          </Typography>
          <FormControl fullWidth variant="outlined" sx={{ mt: 1 }}>
            <InputLabel id="new-status-label">New Status</InputLabel>
            <Select
              labelId="new-status-label"
              id="new-status"
              value={newStatus}
              onChange={(e) => setNewStatus(e.target.value)}
              label="New Status"
            >
              <MenuItem value="open">Open</MenuItem>
              <MenuItem value="in_progress">In Progress</MenuItem>
              <MenuItem value="closed">Closed</MenuItem>
            </Select>
          </FormControl>
          {error && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {error}
            </Alert>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setStatusDialogOpen(false)} color="primary">
            Cancel
          </Button>
          <Button 
            onClick={handleStatusUpdate} 
            color="primary" 
            variant="contained"
            disabled={statusUpdateLoading}
          >
            {statusUpdateLoading ? <CircularProgress size={24} /> : "Update Status"}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Snackbar for Status Update Feedback */}
      <Snackbar
        open={snackbarOpen}
        autoHideDuration={6000}
        onClose={() => setSnackbarOpen(false)}
        message={snackbarMessage}
      />
    </Box>
  );
}

export default TicketDetail;
