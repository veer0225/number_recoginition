import React from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Paper,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Chip,
  LinearProgress,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  DirectionsCar,
  CloudUpload,
  Work,
  TrendingUp,
  CheckCircle,
  Error,
  Schedule,
  Refresh,
} from '@mui/icons-material';
import { useQuery } from '@tanstack/react-query';
import { analyticsApi, DashboardStats } from '../../services/api';
import { format } from 'date-fns';

const StatCard: React.FC<{
  title: string;
  value: string | number;
  icon: React.ReactNode;
  color: string;
  subtitle?: string;
}> = ({ title, value, icon, color, subtitle }) => (
  <Card sx={{ height: '100%' }}>
    <CardContent>
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
        <Box
          sx={{
            p: 1,
            borderRadius: 2,
            backgroundColor: color,
            color: 'white',
            mr: 2,
          }}
        >
          {icon}
        </Box>
        <Box>
          <Typography variant="h4" component="div" sx={{ fontWeight: 'bold' }}>
            {value}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {title}
          </Typography>
          {subtitle && (
            <Typography variant="caption" color="text.secondary">
              {subtitle}
            </Typography>
          )}
        </Box>
      </Box>
    </CardContent>
  </Card>
);

const RecentActivity: React.FC<{
  title: string;
  items: Array<{
    id: number;
    primary: string;
    secondary: string;
    icon: React.ReactNode;
    timestamp: string;
  }>;
}> = ({ title, items }) => (
  <Card sx={{ height: '100%' }}>
    <CardContent>
      <Typography variant="h6" gutterBottom>
        {title}
      </Typography>
      <List>
        {items.map((item, index) => (
          <ListItem key={item.id || index} divider={index < items.length - 1}>
            <ListItemIcon>{item.icon}</ListItemIcon>
            <ListItemText
              primary={item.primary}
              secondary={
                <Box>
                  <Typography variant="body2" color="text.secondary">
                    {item.secondary}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    {format(new Date(item.timestamp), 'MMM dd, HH:mm')}
                  </Typography>
                </Box>
              }
            />
          </ListItem>
        ))}
      </List>
    </CardContent>
  </Card>
);

const Dashboard: React.FC = () => {
  const {
    data: dashboardData,
    isLoading,
    error,
    refetch,
  } = useQuery<DashboardStats>({
    queryKey: ['dashboard-stats'],
    queryFn: analyticsApi.getDashboardStats,
    refetchInterval: 30000, // Refetch every 30 seconds
  });

  const handleRefresh = () => {
    refetch();
  };

  if (isLoading) {
    return (
      <Box>
        <Typography variant="h4" gutterBottom>
          Dashboard
        </Typography>
        <LinearProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box>
        <Typography variant="h4" gutterBottom>
          Dashboard
        </Typography>
        <Typography color="error">
          Error loading dashboard data. Please try again.
        </Typography>
      </Box>
    );
  }

  const stats = dashboardData?.overview || {
    total_plates: 0,
    plates_today: 0,
    total_jobs: 0,
    active_jobs: 0,
    average_confidence: 0,
    success_rate: 0,
  };

  const recentPlates = dashboardData?.recent_plates || [];
  const recentJobs = dashboardData?.recent_jobs || [];

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'processing':
        return 'info';
      case 'failed':
        return 'error';
      case 'pending':
        return 'warning';
      default:
        return 'default';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle />;
      case 'processing':
        return <Schedule />;
      case 'failed':
        return <Error />;
      case 'pending':
        return <Schedule />;
      default:
        return <Work />;
    }
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          Dashboard
        </Typography>
        <Tooltip title="Refresh">
          <IconButton onClick={handleRefresh}>
            <Refresh />
          </IconButton>
        </Tooltip>
      </Box>

      <Grid container spacing={3}>
        {/* Statistics Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Plates"
            value={stats.total_plates.toLocaleString()}
            icon={<DirectionsCar />}
            color="#1976d2"
            subtitle="All time"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Plates Today"
            value={stats.plates_today.toLocaleString()}
            icon={<TrendingUp />}
            color="#2e7d32"
            subtitle="Last 24 hours"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Active Jobs"
            value={stats.active_jobs}
            icon={<Work />}
            color="#ed6c02"
            subtitle={`of ${stats.total_jobs} total`}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Success Rate"
            value={`${stats.success_rate.toFixed(1)}%`}
            icon={<CheckCircle />}
            color="#9c27b0"
            subtitle={`${stats.average_confidence.toFixed(3)} avg confidence`}
          />
        </Grid>

        {/* Recent Plates */}
        <Grid item xs={12} md={6}>
          <RecentActivity
            title="Recent Plates"
            items={recentPlates.map((plate) => ({
              id: plate.id,
              primary: plate.plate_number,
              secondary: `${plate.source_type} • ${(plate.confidence * 100).toFixed(1)}% confidence`,
              icon: <DirectionsCar />,
              timestamp: plate.detected_at,
            }))}
          />
        </Grid>

        {/* Recent Jobs */}
        <Grid item xs={12} md={6}>
          <RecentActivity
            title="Recent Jobs"
            items={recentJobs.map((job) => ({
              id: job.id,
              primary: job.name,
              secondary: `${job.progress.toFixed(1)}% complete`,
              icon: getStatusIcon(job.status),
              timestamp: job.created_at,
            }))}
          />
        </Grid>

        {/* System Status */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                System Status
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} sm={6} md={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="success.main">
                      Online
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      API Status
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="success.main">
                      Active
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      AI Models
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="success.main">
                      Connected
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Database
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Typography variant="h6" color="success.main">
                      Ready
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Processing Queue
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
