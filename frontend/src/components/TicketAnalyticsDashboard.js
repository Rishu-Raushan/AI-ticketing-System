import React, { useState, useEffect, useRef } from 'react';
import { 
  Box, 
  Card, 
  CardContent, 
  Typography, 
  Grid, 
  CircularProgress,
  Divider,
  Chip,
  Paper,
  List,
  ListItem,
  ListItemText,
  useTheme,
  LinearProgress,
  ToggleButtonGroup,
  ToggleButton,
  Alert
} from '@mui/material';
import { useThemeMode } from '../ThemeContext';
import api from '../api';
import {
  PieChart, Pie, Cell, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  LineChart, Line, ReferenceLine,
  Area, AreaChart, Brush,
  Sector
} from 'recharts';
import ZoomInIcon from '@mui/icons-material/ZoomIn';
import ZoomOutIcon from '@mui/icons-material/ZoomOut';
import PanToolIcon from '@mui/icons-material/PanTool';

const TicketAnalyticsDashboard = () => {
  const { mode } = useThemeMode();
  const theme = useTheme();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState({
    open_count: 0,
    closed_count: 0,
    avg_resolution_hours: 0
  });
  const [ticketsByType, setTicketsByType] = useState([]);
  const [ticketsByPriority, setTicketsByPriority] = useState([]);
  const [topSkills, setTopSkills] = useState([]);
  const [moderatorUtilization, setModeratorUtilization] = useState([]);
  const [zoomMode, setZoomMode] = useState('none');
  const [timeSeriesData, setTimeSeriesData] = useState([]);

  // Colors for charts
  const typeColors = ['#4CAF50', '#2196F3', '#FF9800', '#F44336', '#9C27B0'];
  const priorityColors = ['#90CAF9', '#42A5F5', '#FFA726', '#F44336'];

  useEffect(() => {
    fetchAnalytics();
    setTimeSeriesData(generateMockTimeSeriesData());
  }, []);

  // Generate mock time series data for the last 30 days
  const generateMockTimeSeriesData = () => {
    const data = [];
    const today = new Date();
    
    for (let i = 29; i >= 0; i--) {
      const date = new Date();
      date.setDate(today.getDate() - i);
      const formattedDate = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
      
      // Generate some realistic-looking data with weekly patterns
      const isWeekend = date.getDay() === 0 || date.getDay() === 6;
      const baseCreated = isWeekend ? 2 + Math.floor(Math.random() * 5) : 5 + Math.floor(Math.random() * 10);
      const baseResolved = isWeekend ? 1 + Math.floor(Math.random() * 3) : 4 + Math.floor(Math.random() * 9);
      
      data.push({
        date: formattedDate,
        created: baseCreated,
        resolved: baseResolved,
      });
    }
    
    return data;
  };

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      
      try {
        // Get basic ticket stats
        const statsRes = await api.get('/tickets/stats');
        setStats(statsRes.data);
      } catch (statsError) {
        console.error('Error fetching ticket stats:', statsError);
        // Continue with fallback data
      }
      
      try {
        // Get ticket distribution by type
        const typesRes = await api.get('/tickets/stats/by-type');
        const typesData = typesRes.data.map((item, index) => ({
          id: item.type,
          value: item.count,
          label: formatTicketType(item.type),
          color: typeColors[index % typeColors.length]
        }));
        setTicketsByType(typesData);
      } catch (typesError) {
        console.error('Error fetching ticket types:', typesError);
        // Continue with fallback data
      }
      
      try {
        // Get ticket distribution by priority
        const priorityRes = await api.get('/tickets/stats/by-priority');
        const priorityData = priorityRes.data.map((item, index) => ({
          id: item.priority,
          value: item.count,
          label: item.priority.charAt(0).toUpperCase() + item.priority.slice(1),
          color: priorityColors[index % priorityColors.length]
        }));
        setTicketsByPriority(priorityData);
      } catch (priorityError) {
        console.error('Error fetching ticket priorities:', priorityError);
        // Continue with fallback data
      }
      
      try {
        // Get top required skills
        const skillsRes = await api.get('/tickets/stats/top-skills');
        setTopSkills(skillsRes.data);
      } catch (skillsError) {
        console.error('Error fetching top skills:', skillsError);
        // Continue with fallback data
      }
      
      try {
        // Get moderator utilization
        const moderatorsRes = await api.get('/tickets/stats/moderator-utilization');
        setModeratorUtilization(moderatorsRes.data);
      } catch (moderatorsError) {
        console.error('Error fetching moderator utilization:', moderatorsError);
        // Continue with fallback data
      }
      
    } catch (err) {
      console.error('Error in fetchAnalytics:', err);
      setError("Failed to load analytics data. Using fallback data for visualization.");
    } finally {
      // Ensure loading is set to false after all operations
      setTimeout(() => setLoading(false), 500); // Small delay for better UX
    }
  };

  const formatTicketType = (type) => {
    // Convert snake_case to Title Case
    return type
      .replace(/_/g, ' ')
      .split(' ')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  const handleZoomModeChange = (event, newMode) => {
    if (newMode !== null) {
      setZoomMode(newMode);
    }
  };

  // With recharts, we don't need this function anymore as we're using Brush component
  // for zoom functionality. This is kept as a placeholder in case we want to
  // add other zoom-related functionality in the future
  const getZoomOptions = () => {
    switch (zoomMode) {
      case 'zoom':
        return 'zoom';
      case 'pan':
        return 'pan';
      default:
        return 'none';
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
        <CircularProgress />
      </Box>
    );
  }
  
  if (error) {
    return (
      <Box sx={{ p: 4 }}>
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
        <Typography variant="body1">
          Using fallback data for visualization. Some features may be limited.
        </Typography>
      </Box>
    );
  }

  // Fallback data for development if the endpoints aren't ready
  const fallbackPieData = [
    { id: 'bug', value: 35, label: 'Bug', color: '#F44336' },
    { id: 'feature_request', value: 25, label: 'Feature Request', color: '#4CAF50' },
    { id: 'question', value: 20, label: 'Question', color: '#2196F3' },
    { id: 'support', value: 15, label: 'Support', color: '#FF9800' },
    { id: 'other', value: 5, label: 'Other', color: '#9C27B0' }
  ];

  const fallbackPriorityData = [
    { id: 'low', value: 20, label: 'Low', color: '#90CAF9' },
    { id: 'medium', value: 45, label: 'Medium', color: '#42A5F5' },
    { id: 'high', value: 25, label: 'High', color: '#FFA726' },
    { id: 'critical', value: 10, label: 'Critical', color: '#F44336' }
  ];

  const fallbackSkills = [
    { skill: 'React', count: 24 },
    { skill: 'Node.js', count: 18 },
    { skill: 'Database', count: 16 },
    { skill: 'DevOps', count: 12 },
    { skill: 'UI/UX', count: 10 }
  ];

  const pieData = ticketsByType.length > 0 ? ticketsByType : fallbackPieData;
  const priorityData = ticketsByPriority.length > 0 ? ticketsByPriority : fallbackPriorityData;
  const skillsData = topSkills.length > 0 ? topSkills : fallbackSkills;

  return (
    <Box sx={{ p: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5">
          AI Ticket Analytics Dashboard
        </Typography>
        <ToggleButtonGroup
          value={zoomMode}
          exclusive
          onChange={handleZoomModeChange}
          aria-label="chart zoom mode"
          size="small"
        >
          <ToggleButton value="none" aria-label="no zoom">
            None
          </ToggleButton>
          <ToggleButton value="zoom" aria-label="zoom">
            <ZoomInIcon fontSize="small" />
          </ToggleButton>
          <ToggleButton value="pan" aria-label="pan">
            <PanToolIcon fontSize="small" />
          </ToggleButton>
        </ToggleButtonGroup>
      </Box>
      
      <Grid container spacing={3}>
        {/* Stats Cards */}
        <Grid item xs={12} md={4}>
          <Card sx={{ 
            height: '100%', 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" color="textSecondary" gutterBottom>
                Open Tickets
              </Typography>
              <Typography variant="h3" component="div" sx={{ color: '#42A5F5' }}>
                {stats.open_count}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={4}>
          <Card sx={{ 
            height: '100%', 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" color="textSecondary" gutterBottom>
                Closed Tickets
              </Typography>
              <Typography variant="h3" component="div" sx={{ color: '#4CAF50' }}>
                {stats.closed_count}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={4}>
          <Card sx={{ 
            height: '100%', 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" color="textSecondary" gutterBottom>
                Avg. Resolution Time
              </Typography>
              <Typography variant="h3" component="div" sx={{ color: '#FF9800' }}>
                {stats.avg_resolution_hours} hrs
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Charts */}
        <Grid item xs={12} md={6}>
          <Card sx={{ 
            height: '100%', 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Tickets by Type
              </Typography>
              <Box sx={{ height: 300, display: 'flex', justifyContent: 'center' }}>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      labelLine={true}
                      label={({ name, percent, value }) => `${name}: ${value} (${(percent * 100).toFixed(0)}%)`}
                      outerRadius={110}
                      innerRadius={60}
                      fill="#8884d8"
                      dataKey="value"
                      nameKey="label"
                      paddingAngle={2}
                    >
                      {pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color || typeColors[index % typeColors.length]} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value, name) => [`${value} tickets`, name]} />
                    <Legend layout="vertical" align="right" verticalAlign="middle" />
                  </PieChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Card sx={{ 
            height: '100%', 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Tickets by Priority
              </Typography>
              <Box sx={{ height: 300, display: 'flex', justifyContent: 'center' }}>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart
                    data={priorityData.map(item => ({
                      name: item.label,
                      value: item.value,
                      color: item.color
                    }))}
                    margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke={mode === 'dark' ? '#444' : '#ccc'} />
                    <XAxis 
                      dataKey="name" 
                      tick={{ fill: mode === 'dark' ? '#fff' : '#333' }}
                      label={{ 
                        value: 'Priority Level', 
                        position: 'insideBottom', 
                        offset: -5,
                        fill: mode === 'dark' ? '#aaa' : '#666'
                      }}
                    />
                    <YAxis 
                      tick={{ fill: mode === 'dark' ? '#fff' : '#333' }}
                      label={{ 
                        value: 'Number of Tickets', 
                        angle: -90, 
                        position: 'insideLeft',
                        fill: mode === 'dark' ? '#aaa' : '#666'
                      }}
                    />
                    <Tooltip 
                      formatter={(value) => [`${value} tickets`, 'Count']}
                      contentStyle={{
                        backgroundColor: mode === 'dark' ? '#333' : '#fff',
                        color: mode === 'dark' ? '#fff' : '#333',
                        border: `1px solid ${mode === 'dark' ? '#444' : '#ddd'}`
                      }}
                    />
                    <Bar 
                      dataKey="value" 
                      name="Tickets"
                      radius={[4, 4, 0, 0]}
                    >
                      {priorityData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        {/* Top Required Skills */}
        <Grid item xs={12} md={6}>
          <Card sx={{ 
            height: '100%', 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Top Required Skills
              </Typography>
              <List>
                {skillsData.map((item, index) => (
                  <ListItem key={index} divider={index < skillsData.length - 1}>
                    <ListItemText 
                      primary={item.skill} 
                      secondary={`${item.count} tickets`}
                    />
                    <Chip 
                      label={item.count} 
                      size="small" 
                      color="primary"
                      sx={{ ml: 1 }}
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
        
        {/* AI Insights */}
        <Grid item xs={12} md={6}>
          <Card sx={{ 
            height: '100%', 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1
          }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                AI Insights
              </Typography>
              <Box sx={{ p: 2, bgcolor: mode === 'dark' ? 'rgba(0,0,0,0.2)' : 'rgba(0,0,0,0.05)', borderRadius: 1, mb: 2 }}>
                <Typography variant="body2" sx={{ fontStyle: 'italic' }}>
                  Based on current ticket trends, we recommend allocating more resources to
                  bug fixing and feature development teams. The highest volume of tickets is 
                  related to UI/UX issues and database connectivity problems.
                </Typography>
              </Box>
              <Typography variant="subtitle2" gutterBottom>
                Recommended Skill Focus:
              </Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mb: 2 }}>
                {['React', 'UI/UX', 'Database', 'API'].map((skill, i) => (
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
            </CardContent>
          </Card>
        </Grid>

        {/* Time Series Chart with Zoom/Pan */}
        <Grid item xs={12}>
          <Card sx={{ 
            bgcolor: mode === 'dark' ? '#272741' : '#f9fafc',
            borderRadius: 2,
            boxShadow: 1,
            mb: 3
          }}>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">
                  Ticket Trends (30 Days)
                </Typography>
                <ToggleButtonGroup
                  value={zoomMode}
                  exclusive
                  onChange={handleZoomModeChange}
                  size="small"
                  aria-label="chart controls"
                >
                  <ToggleButton value="none" aria-label="no zoom">
                    None
                  </ToggleButton>
                  <ToggleButton value="zoom" aria-label="zoom mode">
                    <ZoomInIcon fontSize="small" />
                  </ToggleButton>
                  <ToggleButton value="pan" aria-label="pan mode">
                    <PanToolIcon fontSize="small" />
                  </ToggleButton>
                </ToggleButtonGroup>
              </Box>
              
              <Box sx={{ height: 300, width: '100%' }}>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart
                    data={timeSeriesData}
                    margin={{ top: 20, right: 30, left: 20, bottom: 30 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke={mode === 'dark' ? '#444' : '#ccc'} />
                    <XAxis 
                      dataKey="date"
                      height={60}
                      tick={{ 
                        fill: mode === 'dark' ? '#fff' : '#333',
                        angle: 45,
                        textAnchor: 'start',
                        fontSize: 12
                      }}
                      tickMargin={10}
                      label={{ 
                        value: 'Date', 
                        position: 'insideBottom', 
                        offset: -15,
                        fill: mode === 'dark' ? '#aaa' : '#666'
                      }}
                    />
                    <YAxis 
                      tick={{ fill: mode === 'dark' ? '#fff' : '#333' }}
                      label={{ 
                        value: 'Number of Tickets', 
                        angle: -90, 
                        position: 'insideLeft',
                        fill: mode === 'dark' ? '#aaa' : '#666'
                      }}
                    />
                    <Tooltip 
                      contentStyle={{
                        backgroundColor: mode === 'dark' ? '#333' : '#fff',
                        color: mode === 'dark' ? '#fff' : '#333',
                        border: `1px solid ${mode === 'dark' ? '#444' : '#ddd'}`
                      }}
                      formatter={(value, name) => [
                        `${value} tickets`, 
                        name === 'created' ? 'Created Tickets' : 'Resolved Tickets'
                      ]}
                      labelFormatter={(label) => `Date: ${label}`}
                    />
                    <Legend 
                      verticalAlign="top" 
                      height={36} 
                      formatter={(value) => 
                        value === 'created' ? 'Created Tickets' : 'Resolved Tickets'
                      }
                    />
                    <Line 
                      type="monotone" 
                      dataKey="created" 
                      stroke="#2196F3" 
                      strokeWidth={2}
                      activeDot={{ r: 6 }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="resolved" 
                      stroke="#4CAF50" 
                      strokeWidth={2}
                      activeDot={{ r: 6 }}
                    />
                    {zoomMode !== 'none' && (
                      <Brush 
                        dataKey="date" 
                        height={30} 
                        stroke="#8884d8" 
                        startIndex={20} 
                        endIndex={29}
                        fill={mode === 'dark' ? '#333' : '#eee'}
                        fillOpacity={0.5}
                      />
                    )}
                  </LineChart>
                </ResponsiveContainer>
              </Box>
              
              <Box sx={{ mt: 2, px: 2, py: 1, bgcolor: mode === 'dark' ? 'rgba(0,0,0,0.2)' : 'rgba(0,0,0,0.05)', borderRadius: 1 }}>
                <Typography variant="body2" sx={{ fontStyle: 'italic' }}>
                  Tip: {zoomMode === 'zoom' ? 'Use the brush below the chart to zoom into specific time periods' : 
                       zoomMode === 'pan' ? 'Use the brush below the chart to select different time ranges' : 
                       'Select a mode above to enable interactive chart controls'}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default TicketAnalyticsDashboard;
