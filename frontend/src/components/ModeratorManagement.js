import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  Box, 
  Card, 
  CardContent, 
  Typography, 
  Grid, 
  Button, 
  TextField, 
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Autocomplete,
  Avatar,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  IconButton,
  Divider,
  Paper,
  Tooltip
} from '@mui/material';
import { useThemeMode } from '../ThemeContext';
import api from '../api';
import PersonIcon from '@mui/icons-material/Person';
import EditIcon from '@mui/icons-material/Edit';
import AddIcon from '@mui/icons-material/Add';
import AssignmentIcon from '@mui/icons-material/Assignment';
import DoneIcon from '@mui/icons-material/Done';
import PersonAddIcon from '@mui/icons-material/PersonAdd';
import LinkIcon from '@mui/icons-material/Link';
import VisibilityIcon from '@mui/icons-material/Visibility';

const ModeratorManagement = () => {
  const { mode } = useThemeMode();
  const [moderators, setModerators] = useState([]);
  const [allUsers, setAllUsers] = useState([]);
  const [selectedModerator, setSelectedModerator] = useState(null);
  const [openDialog, setOpenDialog] = useState(false);
  const [assignmentDialog, setAssignmentDialog] = useState(false);
  const [editMode, setEditMode] = useState(false);
  const [availableSkills, setAvailableSkills] = useState([]);
  const [formData, setFormData] = useState({
    skills: []
  });
  const [unassignedTickets, setUnassignedTickets] = useState([]);
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [moderatorTicketsDialog, setModeratorTicketsDialog] = useState(false);
  const [selectedModeratorTickets, setSelectedModeratorTickets] = useState([]);
  const [selectedModeratorName, setSelectedModeratorName] = useState('');

  useEffect(() => {
    fetchModerators();
    fetchAllUsers();
    fetchAvailableSkills();
    fetchUnassignedTickets();
  }, []);

  const fetchModerators = async () => {
    try {
      const res = await api.get('/users/moderators');
      setModerators(res.data);
    } catch (err) {
      console.error('Error fetching moderators:', err);
    }
  };

  const fetchAllUsers = async () => {
    try {
      const res = await api.get('/users/admin/list');
      setAllUsers(res.data);
    } catch (err) {
      console.error('Error fetching users:', err);
    }
  };

  const fetchAvailableSkills = async () => {
    try {
      const res = await api.get('/skills/list');
      setAvailableSkills(res.data);
    } catch (err) {
      console.error('Error fetching skills:', err);
      // Fallback skills list
      setAvailableSkills([
        'React', 'Angular', 'Vue', 'JavaScript', 'TypeScript',
        'Node.js', 'Express', 'MongoDB', 'SQL', 'PostgreSQL',
        'Java', 'Python', 'C#', '.NET', 'PHP',
        'AWS', 'Azure', 'Google Cloud', 'DevOps', 'Docker',
        'Kubernetes', 'CI/CD', 'Testing', 'UI/UX', 'Mobile',
        'iOS', 'Android', 'Flutter', 'React Native', 'Blockchain'
      ]);
    }
  };

  const fetchUnassignedTickets = async () => {
    try {
      const res = await api.get('/tickets/unassigned');
      setUnassignedTickets(res.data);
    } catch (err) {
      console.error('Error fetching unassigned tickets:', err);
      // Mock data
      setUnassignedTickets([
        { 
          _id: '1', 
          title: 'Database connection issue', 
          priority: 'high', 
          required_skills: ['MongoDB', 'Node.js', 'Database'],
          ai_notes: 'Appears to be a connection string problem.'
        },
        { 
          _id: '2', 
          title: 'UI breaks on mobile view', 
          priority: 'medium', 
          required_skills: ['React', 'UI/UX', 'CSS'],
          ai_notes: 'Responsive design issue affecting iOS devices.'
        },
        { 
          _id: '3', 
          title: 'Authentication error on login', 
          priority: 'critical', 
          required_skills: ['Security', 'Node.js', 'JWT'],
          ai_notes: 'Token validation failing. Needs immediate attention.'
        }
      ]);
    }
  };

  const handleOpenDialog = (moderator = null, isEdit = false) => {
    setSelectedModerator(moderator);
    setEditMode(isEdit);
    
    if (moderator && isEdit) {
      setFormData({
        skills: moderator.skills || []
      });
    } else {
      setFormData({
        skills: []
      });
    }
    
    setOpenDialog(true);
  };

  const handleCloseDialog = () => {
    setOpenDialog(false);
    setSelectedModerator(null);
    setFormData({ skills: [] });
  };

  const handleOpenAssignmentDialog = (ticket) => {
    setSelectedTicket(ticket);
    setAssignmentDialog(true);
  };

  const handleViewTicket = (ticket) => {
    // Navigate to ticket details page
    window.open(`/ticket/${ticket._id}`, '_blank');
  };

  const handleCloseAssignmentDialog = () => {
    setAssignmentDialog(false);
    setSelectedTicket(null);
  };

  const handleUpdateSkills = async () => {
    try {
      await api.post(`/users/admin/${selectedModerator._id}/update-skills`, {
        skills: formData.skills
      });
      
      fetchModerators();
      handleCloseDialog();
    } catch (err) {
      console.error('Error updating moderator skills:', err);
    }
  };

  const handleAssignTicket = async (moderatorId) => {
    if (!selectedTicket || !moderatorId) return;
    
    try {
      await api.post(`/tickets/${selectedTicket._id}/assign`, {
        user_id: moderatorId
      });
      
      fetchUnassignedTickets();
      handleCloseAssignmentDialog();
    } catch (err) {
      console.error('Error assigning ticket:', err);
    }
  };

  const handleViewModeratorTickets = async (moderator) => {
    try {
      setSelectedModeratorName(moderator.username);
      console.log(`🔍 Fetching tickets for moderator: ${moderator.username} (ID: ${moderator._id})`);
      
      // Use admin/all endpoint to get all tickets, then filter by assigned moderator
      const res = await api.get('/tickets/admin/all');
      console.log(`📋 Total tickets from admin/all: ${res.data.length}`);
      
      // Filter tickets assigned to this specific moderator
      const assignedTickets = res.data.filter(ticket => {
        const isAssigned = ticket.assigned_to_id === moderator._id;
        if (isAssigned) {
          console.log(`✅ Found assigned ticket: ${ticket.title} → ${moderator.username}`);
        }
        return isAssigned;
      });
      
      console.log(`🎯 Filtered tickets for ${moderator.username}: ${assignedTickets.length}`);
      setSelectedModeratorTickets(assignedTickets);
      setModeratorTicketsDialog(true);
      
    } catch (err) {
      console.error('❌ Error fetching moderator tickets:', err);
      console.error('❌ Error details:', err.response?.data);
      
      // Set empty array and still show dialog with error message
      setSelectedModeratorTickets([]);
      setModeratorTicketsDialog(true);
    }
  };

  const handleCloseModeratorTicketsDialog = () => {
    setModeratorTicketsDialog(false);
    setSelectedModeratorTickets([]);
    setSelectedModeratorName('');
  };

  const findBestModerators = (ticket) => {
    // Calculate skill match scores
    const ticketSkills = ticket.required_skills || [];
    
    return moderators.map(mod => {
      const modSkills = mod.skills || [];
      let matchScore = 0;
      
      // Calculate the number of matching skills
      ticketSkills.forEach(skill => {
        if (modSkills.some(s => s.toLowerCase() === skill.toLowerCase())) {
          matchScore += 1;
        }
      });
      
      // Calculate match percentage
      const matchPercentage = ticketSkills.length ? 
        Math.round((matchScore / ticketSkills.length) * 100) : 0;
      
      return {
        ...mod,
        matchScore,
        matchPercentage
      };
    })
    .sort((a, b) => b.matchPercentage - a.matchPercentage);
  };

  const renderSkillChips = (skills) => {
    return (
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 1 }}>
        {skills && skills.map((skill, i) => (
          <Chip 
            key={i} 
            label={skill} 
            size="small"
            sx={{ 
              bgcolor: mode === 'dark' ? 'primary.dark' : 'primary.light',
              color: mode === 'dark' ? 'white' : 'primary.dark'
            }}
          />
        ))}
      </Box>
    );
  };

  return (
    <Box sx={{ p: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5">
          Moderator Management
        </Typography>
        <Button 
          variant="contained" 
          startIcon={<PersonAddIcon />}
          onClick={() => handleOpenDialog(null, false)}
        >
          New Moderator
        </Button>
      </Box>
      
      <Grid container spacing={3}>
        {/* Moderators List */}
        <Grid item xs={12} md={6}>
          <Card sx={{ 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Current Moderators
              </Typography>
              
              <List>
                {moderators.map((mod) => (
                  <Paper 
                    key={mod._id} 
                    elevation={1}
                    sx={{ 
                      mb: 2, 
                      p: 1,
                      bgcolor: mode === 'dark' ? 'rgba(66,66,100,0.4)' : 'rgba(248,249,250,1)'
                    }}
                  >
                    <ListItem
                      secondaryAction={
                        <IconButton 
                          edge="end" 
                          onClick={() => handleOpenDialog(mod, true)}
                        >
                          <EditIcon />
                        </IconButton>
                      }
                    >
                      <ListItemAvatar>
                        <Avatar sx={{ bgcolor: 'primary.main' }}>
                          <PersonIcon />
                        </Avatar>
                      </ListItemAvatar>
                      <ListItemText
                        primary={mod.username}
                        secondary={mod.email}
                      />
                    </ListItem>
                    <Box sx={{ px: 2, pb: 1 }}>
                      <Typography variant="subtitle2" color="textSecondary" sx={{ mt: 1 }}>
                        Skills:
                      </Typography>
                      {renderSkillChips(mod.skills)}
                      
                      <Typography variant="subtitle2" color="textSecondary" sx={{ mt: 2 }}>
                        Current Workload:
                      </Typography>
                      <Box sx={{ display: 'flex', alignItems: 'center', mt: 0.5 }}>
                        <Typography variant="body2">
                          {mod.assigned_tickets || 0} assigned tickets
                        </Typography>
                        <Button 
                          variant="text" 
                          size="small" 
                          startIcon={<AssignmentIcon />}
                          sx={{ ml: 2 }}
                          onClick={() => handleViewModeratorTickets(mod)}
                        >
                          View
                        </Button>
                      </Box>
                    </Box>
                  </Paper>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
        
        {/* Unassigned Tickets */}
        <Grid item xs={12} md={6}>
          <Card sx={{ 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1,
            height: '100%'
          }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Unassigned Tickets
              </Typography>
              
              <List>
                {unassignedTickets.map((ticket) => (
                  <Paper 
                    key={ticket._id} 
                    elevation={2}
                    sx={{ 
                      mb: 3, 
                      p: 2,
                      bgcolor: mode === 'dark' ? 'rgba(66,66,100,0.6)' : 'rgba(255,255,255,1)',
                      border: mode === 'dark' ? '1px solid rgba(144, 202, 249, 0.12)' : '1px solid rgba(0,0,0,0.12)',
                      borderRadius: 2,
                      transition: 'all 0.3s ease',
                      '&:hover': {
                        elevation: 4,
                        transform: 'translateY(-2px)',
                        borderColor: mode === 'dark' ? 'rgba(144, 202, 249, 0.3)' : 'rgba(25, 118, 210, 0.3)'
                      }
                    }}
                  >
                    <ListItem
                      sx={{ 
                        pr: 20, // Add more right padding to prevent overlap
                        flexDirection: 'column',
                        alignItems: 'stretch'
                      }}
                    >
                      <Box sx={{ 
                        display: 'flex', 
                        justifyContent: 'space-between', 
                        alignItems: 'flex-start',
                        width: '100%'
                      }}>
                        <Box sx={{ flex: 1, pr: 2 }}>
                          <ListItemText
                            primary={
                              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                                <Typography variant="subtitle1">
                                  {ticket.title}
                                </Typography>
                                <Chip 
                                  size="small" 
                                  label={ticket.priority} 
                                  color={
                                    ticket.priority === 'critical' ? 'error' :
                                    ticket.priority === 'high' ? 'warning' :
                                    ticket.priority === 'medium' ? 'info' : 'success'
                                  }
                                  sx={{ ml: 1 }}
                                />
                              </Box>
                            }
                            secondary={`AI Analysis: ${ticket.ai_notes || 'Not available'}`}
                          />
                        </Box>
                        
                        <Box sx={{ 
                          display: 'flex', 
                          flexDirection: 'column',
                          gap: 1,
                          minWidth: '120px',
                          alignItems: 'stretch'
                        }}>
                          <Button
                            variant="outlined"
                            size="small"
                            startIcon={<VisibilityIcon />}
                            onClick={() => handleViewTicket(ticket)}
                            sx={{
                              bgcolor: mode === 'dark' ? 'rgba(144, 202, 249, 0.08)' : 'rgba(25, 118, 210, 0.04)',
                              borderColor: mode === 'dark' ? '#90caf9' : '#1976d2',
                              color: mode === 'dark' ? '#90caf9' : '#1976d2',
                              fontWeight: 600,
                              fontSize: '0.75rem',
                              py: 0.5,
                              px: 2,
                              '&:hover': {
                                bgcolor: mode === 'dark' ? 'rgba(144, 202, 249, 0.12)' : 'rgba(25, 118, 210, 0.08)',
                                borderColor: mode === 'dark' ? '#90caf9' : '#1976d2',
                              }
                            }}
                          >
                            VIEW
                          </Button>
                          <Button
                            variant="contained"
                            size="small"
                            startIcon={<LinkIcon />}
                            onClick={() => handleOpenAssignmentDialog(ticket)}
                            sx={{
                              bgcolor: mode === 'dark' ? '#1976d2' : '#1976d2',
                              color: 'white',
                              fontWeight: 600,
                              fontSize: '0.75rem',
                              py: 0.5,
                              px: 2,
                              '&:hover': {
                                bgcolor: mode === 'dark' ? '#1565c0' : '#1565c0',
                              }
                            }}
                          >
                            ASSIGN
                          </Button>
                        </Box>
                      </Box>
                    </ListItem>
                    <Box sx={{ px: 2, pb: 1 }}>
                      <Typography variant="subtitle2" color="textSecondary" sx={{ mt: 1 }}>
                        Required Skills:
                      </Typography>
                      {renderSkillChips(ticket.required_skills)}
                      
                      <Typography variant="subtitle2" color="textSecondary" sx={{ mt: 2 }}>
                        Recommended Moderators:
                      </Typography>
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mt: 0.5 }}>
                        {findBestModerators(ticket).slice(0, 3).map((mod, i) => (
                          <Chip 
                            key={i}
                            avatar={<Avatar>{mod.username.charAt(0).toUpperCase()}</Avatar>}
                            label={`${mod.username} (${mod.matchPercentage}% match)`}
                            onClick={() => handleOpenAssignmentDialog(ticket)}
                            size="small"
                            sx={{ mt: 1 }}
                          />
                        ))}
                      </Box>
                    </Box>
                  </Paper>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
      
      {/* Edit/Create Moderator Dialog */}
      <Dialog open={openDialog} onClose={handleCloseDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          {editMode ? 'Edit Moderator Skills' : 'Create New Moderator'}
        </DialogTitle>
        <DialogContent>
          {editMode ? (
            <Box sx={{ mt: 2 }}>
              <Typography variant="subtitle1" gutterBottom>
                {selectedModerator?.username}
              </Typography>
              <Typography variant="body2" color="textSecondary" paragraph>
                {selectedModerator?.email}
              </Typography>
              
              <Autocomplete
                multiple
                id="moderator-skills"
                options={availableSkills}
                value={formData.skills}
                onChange={(e, newValue) => setFormData({ ...formData, skills: newValue })}
                renderInput={(params) => (
                  <TextField
                    {...params}
                    label="Skills"
                    placeholder="Add skills"
                    fullWidth
                    margin="normal"
                  />
                )}
                freeSolo
              />
            </Box>
          ) : (
            <Box sx={{ mt: 2 }}>
              <Typography>
                This feature is not yet implemented. Use the Admin Dashboard to create a new moderator.
              </Typography>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          {editMode && (
            <Button 
              onClick={handleUpdateSkills} 
              variant="contained" 
              color="primary" 
              startIcon={<DoneIcon />}
            >
              Save Skills
            </Button>
          )}
        </DialogActions>
      </Dialog>
      
      {/* Assign Ticket Dialog */}
      <Dialog open={assignmentDialog} onClose={handleCloseAssignmentDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          Assign Ticket: {selectedTicket?.title}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ mt: 2 }}>
            <Typography variant="h6" gutterBottom>
              Required Skills:
            </Typography>
            {selectedTicket && renderSkillChips(selectedTicket.required_skills)}
            
            <Typography variant="h6" sx={{ mt: 3 }}>
              Best Matching Moderators:
            </Typography>
            
            <List>
              {selectedTicket && findBestModerators(selectedTicket).map((mod) => (
                <ListItem key={mod._id} divider>
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: 'primary.main' }}>
                      {mod.username.charAt(0).toUpperCase()}
                    </Avatar>
                  </ListItemAvatar>
                  <ListItemText
                    primary={mod.username}
                    secondary={
                      <Box>
                        <Typography variant="body2" component="span">
                          Skill match: {mod.matchPercentage}%
                        </Typography>
                        <br />
                        <Typography variant="body2" component="span" color="textSecondary">
                          Current workload: {mod.assigned_tickets || 0} tickets
                        </Typography>
                      </Box>
                    }
                  />
                  <Button
                    variant="contained"
                    size="small"
                    onClick={() => handleAssignTicket(mod._id)}
                  >
                    Assign
                  </Button>
                </ListItem>
              ))}
            </List>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseAssignmentDialog}>Cancel</Button>
        </DialogActions>
      </Dialog>
      
      {/* Moderator Tickets Dialog */}
      <Dialog 
        open={moderatorTicketsDialog} 
        onClose={handleCloseModeratorTicketsDialog} 
        maxWidth="md" 
        fullWidth
      >
        <DialogTitle>
          Tickets Assigned to {selectedModeratorName}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ mt: 2 }}>
            {selectedModeratorTickets.length === 0 ? (
              <Typography variant="body1" sx={{ textAlign: 'center', py: 4, color: 'text.secondary' }}>
                No tickets are currently assigned to this moderator.
              </Typography>
            ) : (
              <List>
                {selectedModeratorTickets.map((ticket) => (
                  <Paper 
                    key={ticket._id} 
                    elevation={1}
                    sx={{ 
                      mb: 2, 
                      p: 2,
                      bgcolor: mode === 'dark' ? 'rgba(66,66,100,0.4)' : 'rgba(248,249,250,1)',
                      borderRadius: 2
                    }}
                  >
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
                      <Typography variant="h6" sx={{ flex: 1 }}>
                        {ticket.title}
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        {ticket.priority && (
                          <Chip 
                            size="small" 
                            label={ticket.priority} 
                            color={
                              ticket.priority === 'critical' ? 'error' :
                              ticket.priority === 'high' ? 'warning' :
                              ticket.priority === 'medium' ? 'info' : 'success'
                            }
                          />
                        )}
                        {ticket.status && (
                          <Chip 
                            size="small" 
                            label={ticket.status} 
                            variant="outlined"
                          />
                        )}
                      </Box>
                    </Box>
                    
                    <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                      {ticket.description?.length > 150 
                        ? `${ticket.description.substring(0, 150)}...` 
                        : ticket.description}
                    </Typography>
                    
                    {ticket.required_skills && ticket.required_skills.length > 0 && (
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" color="textSecondary" sx={{ mb: 1 }}>
                          Required Skills:
                        </Typography>
                        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                          {ticket.required_skills.map((skill, index) => (
                            <Chip 
                              key={index}
                              label={skill}
                              size="small"
                              variant="outlined"
                              color="primary"
                            />
                          ))}
                        </Box>
                      </Box>
                    )}
                    
                    {ticket.ai_notes && (
                      <Box sx={{ mt: 2, p: 2, bgcolor: mode === 'dark' ? 'rgba(0,0,0,0.2)' : 'rgba(0,0,0,0.05)', borderRadius: 1 }}>
                        <Typography variant="subtitle2" color="textSecondary" sx={{ mb: 1 }}>
                          AI Analysis:
                        </Typography>
                        <Typography variant="body2" sx={{ fontStyle: 'italic' }}>
                          {ticket.ai_notes}
                        </Typography>
                      </Box>
                    )}
                    
                    <Box sx={{ mt: 2, display: 'flex', justifyContent: 'flex-end' }}>
                      <Button
                        variant="contained"
                        size="small"
                        component={Link}
                        to={`/ticket/${ticket._id}`}
                      >
                        View Ticket
                      </Button>
                    </Box>
                  </Paper>
                ))}
              </List>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseModeratorTicketsDialog}>Close</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ModeratorManagement;
