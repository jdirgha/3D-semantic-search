import React from 'react';
import { Box, Typography, Grid, Paper, LinearProgress, Chip } from '@mui/material';
import SpeedIcon from '@mui/icons-material/Speed';
import CategoryIcon from '@mui/icons-material/Category';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import DataUsageIcon from '@mui/icons-material/DataUsage';

function SearchAnalytics({ analytics, query }) {
  if (!analytics) return null;

  const MetricCard = ({ icon, label, value, sublabel, color = '#667eea' }) => (
    <Paper 
      sx={{ 
        p: 2.5, 
        bgcolor: 'rgba(15, 23, 42, 0.6)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(157, 80, 187, 0.2)',
        borderRadius: 2,
        transition: 'all 0.3s ease',
        '&:hover': {
          borderColor: 'rgba(157, 80, 187, 0.4)',
          transform: 'translateY(-2px)',
        }
      }}
    >
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 1.5 }}>
        <Box sx={{ 
          p: 1, 
          borderRadius: 1.5, 
          bgcolor: `${color}20`,
          mr: 1.5,
          display: 'flex'
        }}>
          {icon}
        </Box>
        <Typography variant="caption" color="text.secondary" fontWeight="500">
          {label}
        </Typography>
      </Box>
      <Typography variant="h4" fontWeight="600" sx={{ color, mb: 0.5 }}>
        {value}
      </Typography>
      {sublabel && (
        <Typography variant="caption" color="text.secondary">
          {sublabel}
        </Typography>
      )}
    </Paper>
  );

  return (
    <Box sx={{ mt: 4, mb: 3 }}>
      {/* Analytics Header */}
      <Box sx={{ mb: 3, textAlign: 'center' }}>
        <Typography variant="h6" fontWeight="400" gutterBottom>
          Search Analytics
        </Typography>
        <Typography variant="caption" color="text.secondary">
          Real-time metrics for "{query}"
        </Typography>
      </Box>

      {/* Key Metrics Grid */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={6} md={3}>
          <MetricCard
            icon={<SpeedIcon sx={{ color: '#10b981', fontSize: 24 }} />}
            label="Response Time"
            value={`${analytics.search_time_ms}ms`}
            sublabel="Search latency"
            color="#10b981"
          />
        </Grid>
        
        <Grid item xs={6} md={3}>
          <MetricCard
            icon={<CheckCircleIcon sx={{ color: '#667eea', fontSize: 24 }} />}
            label="Best Match"
            value={`${analytics.best_match_score}%`}
            sublabel="Similarity score"
            color="#667eea"
          />
        </Grid>
        
        <Grid item xs={6} md={3}>
          <MetricCard
            icon={<CategoryIcon sx={{ color: '#9D50BB', fontSize: 24 }} />}
            label="Consistency"
            value={`${analytics.category_consistency}%`}
            sublabel={`${analytics.unique_categories} categories`}
            color="#9D50BB"
          />
        </Grid>
        
        <Grid item xs={6} md={3}>
          <MetricCard
            icon={<DataUsageIcon sx={{ color: '#f59e0b', fontSize: 24 }} />}
            label="Avg Complexity"
            value={analytics.avg_complexity.toLocaleString()}
            sublabel="vertices"
            color="#f59e0b"
          />
        </Grid>
      </Grid>

      {/* Match Quality Breakdown */}
      <Paper 
        sx={{ 
          p: 3, 
          bgcolor: 'rgba(15, 23, 42, 0.6)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(157, 80, 187, 0.2)',
          borderRadius: 2,
          mb: 2
        }}
      >
        <Typography variant="body2" fontWeight="500" sx={{ mb: 2 }}>
          Match Quality Distribution
        </Typography>
        
        <Box sx={{ mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="caption" color="text.secondary">
              Best Match
            </Typography>
            <Typography variant="caption" fontWeight="600">
              {analytics.best_match_score}%
            </Typography>
          </Box>
          <LinearProgress 
            variant="determinate" 
            value={analytics.best_match_score} 
            sx={{ 
              height: 6, 
              borderRadius: 1,
              bgcolor: 'rgba(157, 80, 187, 0.2)',
              '& .MuiLinearProgress-bar': {
                background: 'linear-gradient(90deg, #667eea 0%, #10b981 100%)',
              }
            }} 
          />
        </Box>

        <Box sx={{ mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="caption" color="text.secondary">
              Average Match
            </Typography>
            <Typography variant="caption" fontWeight="600">
              {analytics.avg_match_score}%
            </Typography>
          </Box>
          <LinearProgress 
            variant="determinate" 
            value={analytics.avg_match_score} 
            sx={{ 
              height: 6, 
              borderRadius: 1,
              bgcolor: 'rgba(157, 80, 187, 0.2)',
              '& .MuiLinearProgress-bar': {
                background: 'linear-gradient(90deg, #667eea 0%, #9D50BB 100%)',
              }
            }} 
          />
        </Box>

        <Box>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="caption" color="text.secondary">
              Lowest Match
            </Typography>
            <Typography variant="caption" fontWeight="600">
              {analytics.worst_match_score}%
            </Typography>
          </Box>
          <LinearProgress 
            variant="determinate" 
            value={analytics.worst_match_score} 
            sx={{ 
              height: 6, 
              borderRadius: 1,
              bgcolor: 'rgba(157, 80, 187, 0.2)',
              '& .MuiLinearProgress-bar': {
                background: 'linear-gradient(90deg, #667eea 0%, #764ba2 100%)',
              }
            }} 
          />
        </Box>
      </Paper>

      {/* Category Breakdown */}
      <Paper 
        sx={{ 
          p: 3, 
          bgcolor: 'rgba(15, 23, 42, 0.6)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(157, 80, 187, 0.2)',
          borderRadius: 2,
        }}
      >
        <Typography variant="body2" fontWeight="500" sx={{ mb: 2 }}>
          Category Distribution
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          {Object.entries(analytics.category_breakdown).map(([category, count]) => (
            <Chip
              key={category}
              label={`${category} (${count})`}
              size="medium"
              sx={{
                bgcolor: category === analytics.dominant_category 
                  ? 'rgba(157, 80, 187, 0.3)' 
                  : 'rgba(102, 126, 234, 0.2)',
                border: '1px solid',
                borderColor: category === analytics.dominant_category
                  ? 'rgba(157, 80, 187, 0.5)'
                  : 'rgba(102, 126, 234, 0.3)',
                fontWeight: category === analytics.dominant_category ? 'bold' : 'normal',
              }}
            />
          ))}
        </Box>
        
        <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
          Dominant category: <strong>{analytics.dominant_category}</strong> ({analytics.category_consistency}% consistency)
        </Typography>
      </Paper>
    </Box>
  );
}

export default SearchAnalytics;

