import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../api";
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
} from "@mui/icons-material";
import ReactMarkdown from "react-markdown";

function TicketDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { token } = useAuth();
  const [ticket, setTicket] = useState(null);
  const [loading, setLoading] = useState(true);
  const [comments, setComments] = useState([]);
  const [comment, setComment] = useState("");
  const [error, setError] = useState("");
  const [attachments, setAttachments] = useState([]);
  const [file, setFile] = useState(null);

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
    try {
      await api.post(`/tickets/${id}/comment`, comment);
      setComment("");
      const res = await api.get(`/tickets/${id}/comments`);
      setComments(res.data);
    } catch (err) {
      console.error("Error adding comment:", err);
      setError(`Failed to add comment: ${err.response?.data?.detail || err.message}`);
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
              <Stack direction="row" spacing={2} sx={{ mb: 3 }}>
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
              </Stack>

              {/* Ticket Description */}
              <Typography variant="h6" gutterBottom sx={{ mt: 3, mb: 2 }}>
                Description
              </Typography>
              <Typography variant="body1" paragraph sx={{ bgcolor: 'grey.50', p: 2, borderRadius: 1 }}>
                {ticket.description}
              </Typography>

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
              
              {comments.length > 0 ? (
                <List>
                  {comments.map((c) => (
                    <ListItem key={c._id} divider sx={{ alignItems: 'flex-start' }}>
                      <Avatar sx={{ mr: 2, mt: 1 }}>
                        <Person />
                      </Avatar>
                      <ListItemText
                        primary={c.comment}
                        secondary={`${new Date(c.timestamp).toLocaleString()}`}
                        sx={{ wordBreak: 'break-word' }}
                      />
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
                  No comments yet. Be the first to comment!
                </Typography>
              )}

              {/* Add Comment Form */}
              <Box component="form" onSubmit={handleComment} sx={{ mt: 3 }}>
                <TextField
                  fullWidth
                  multiline
                  rows={3}
                  variant="outlined"
                  placeholder="Add a comment..."
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  sx={{ mb: 2 }}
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
    </Box>
  );
}

export default TicketDetail;
