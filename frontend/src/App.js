import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  TextField,
  IconButton,
  Typography,
  Card,
  Chip,
  CircularProgress,
  Fade,
  InputAdornment,
  ToggleButtonGroup,
  ToggleButton,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import CloseIcon from '@mui/icons-material/Close';
import TextFieldsIcon from '@mui/icons-material/TextFields';
import ImageIcon from '@mui/icons-material/Image';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import axios from 'axios';
import MeshViewer3D from './MeshViewer3D';
import Starfield from './Starfield';
import SearchAnalytics from './SearchAnalytics';
import ImageUpload from './ImageUpload';

const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: '#9D50BB' },
    background: {
      default: '#0a0e27',
      paper: 'rgba(15, 23, 42, 0.6)',
    },
    text: {
      primary: '#E2E8F0',
      secondary: '#94A3B8',
    },
  },
  typography: {
    fontFamily: '"Inter", "Roboto", sans-serif',
  },
});

const API_BASE = 'http://localhost:5001/api';

function App() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [searchedQuery, setSearchedQuery] = useState('');
  const [searchMode, setSearchMode] = useState('text'); // 'text' or 'image'
  const [categoryFilter, setCategoryFilter] = useState('');
  const [categories, setCategories] = useState([]);

  // Load categories on mount
  useEffect(() => {
    const loadCategories = async () => {
      try {
        const response = await axios.get(`${API_BASE}/categories`);
        setCategories(response.data.categories);
      } catch (err) {
        console.error('Failed to load categories:', err);
      }
    };
    loadCategories();
  }, []);

  const handleSearch = async (searchQuery = null) => {
    const q = searchQuery || query;
    if (!q.trim()) return;

    setLoading(true);
    setError(null);
    setResults([]);
    setAnalytics(null);

    try {
      const response = await axios.post(`${API_BASE}/search`, {
        query: q,
        top_k: 3,
        category_filter: categoryFilter || null
      });

      if (response.data.results.length > 0) {
        setResults(response.data.results);
        setAnalytics(response.data.analytics);
        setSearchedQuery(q);
      } else {
        setError('No results found');
      }
    } catch (err) {
      setError('Search failed');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') handleSearch();
  };

  const handleImageSearch = async (imageFile) => {
    setLoading(true);
    setError(null);
    setResults([]);
    setAnalytics(null);

    try {
      const formData = new FormData();
      formData.append('image', imageFile);
      formData.append('top_k', 3);

      const response = await axios.post(`${API_BASE}/search_image`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      if (response.data.results.length > 0) {
        setResults(response.data.results);
        setAnalytics(response.data.analytics);
        setSearchedQuery(imageFile.name);
      } else {
        setError('No results found');
      }
    } catch (err) {
      setError('Image search failed');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const clearSearch = () => {
    setQuery('');
    setResults([]);
    setError(null);
    setAnalytics(null);
    setSearchedQuery('');
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Starfield />
      
      <Box sx={{ minHeight: '100vh', position: 'relative', zIndex: 1, py: 4 }}>
        <Container maxWidth="md">
          
          {/* Minimal Header */}
          <Box sx={{ textAlign: 'center', mb: 8, mt: 4 }}>
            <Typography 
              variant="h3" 
              fontWeight="300" 
              letterSpacing={-1}
              sx={{
                background: 'linear-gradient(135deg, #667eea 0%, #B565D8 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
                mb: 1
              }}
            >
              NeuroMesh
            </Typography>
            <Typography variant="body2" color="text.secondary" fontWeight="300">
              AI-Powered 3D Search • 2,000+ Models
            </Typography>
          </Box>

          {/* Search Mode Toggle */}
          <Box sx={{ display: 'flex', justifyContent: 'center', mb: 3 }}>
            <ToggleButtonGroup
              value={searchMode}
              exclusive
              onChange={(e, newMode) => { if (newMode) setSearchMode(newMode); }}
              sx={{
                bgcolor: 'rgba(15, 23, 42, 0.6)',
                backdropFilter: 'blur(20px)',
                borderRadius: 2,
                '& .MuiToggleButton-root': {
                  color: 'text.secondary',
                  border: '1px solid rgba(157, 80, 187, 0.2)',
                  '&.Mui-selected': {
                    bgcolor: 'rgba(157, 80, 187, 0.3)',
                    color: '#9D50BB',
                    '&:hover': {
                      bgcolor: 'rgba(157, 80, 187, 0.4)',
                    }
                  }
                }
              }}
            >
              <ToggleButton value="text">
                <TextFieldsIcon sx={{ mr: 1 }} />
                Text Search
              </ToggleButton>
              <ToggleButton value="image">
                <ImageIcon sx={{ mr: 1 }} />
                Image Search
              </ToggleButton>
            </ToggleButtonGroup>
          </Box>

          {/* Search Input Area */}
          <Box sx={{ mb: 6 }}>
            {searchMode === 'text' ? (
              <>
                <Box sx={{ display: 'flex', gap: 2 }}>
                  <TextField
                    fullWidth
                    variant="outlined"
                    placeholder="Search for 3D models..."
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    onKeyPress={handleKeyPress}
                    disabled={loading}
                    InputProps={{
                      startAdornment: (
                        <InputAdornment position="start">
                          <SearchIcon sx={{ color: 'text.secondary' }} />
                        </InputAdornment>
                      ),
                      endAdornment: query && (
                        <InputAdornment position="end">
                          <IconButton size="small" onClick={clearSearch}>
                            <CloseIcon fontSize="small" />
                          </IconButton>
                        </InputAdornment>
                      ),
                    }}
                    sx={{
                      '& .MuiOutlinedInput-root': {
                        borderRadius: 3,
                        bgcolor: 'rgba(15, 23, 42, 0.6)',
                        backdropFilter: 'blur(20px)',
                        border: '1px solid rgba(157, 80, 187, 0.2)',
                        transition: 'all 0.3s ease',
                        '& fieldset': { border: 'none' },
                        '&:hover': {
                          borderColor: 'rgba(157, 80, 187, 0.4)',
                          bgcolor: 'rgba(15, 23, 42, 0.8)',
                        },
                        '&.Mui-focused': {
                          borderColor: '#9D50BB',
                          bgcolor: 'rgba(15, 23, 42, 0.9)',
                        },
                      },
                    }}
                  />

                  {/* Category Filter Dropdown */}
                  <FormControl 
                    sx={{ 
                      minWidth: 180,
                      '& .MuiOutlinedInput-root': {
                        borderRadius: 3,
                        bgcolor: 'rgba(15, 23, 42, 0.6)',
                        backdropFilter: 'blur(20px)',
                        border: '1px solid rgba(157, 80, 187, 0.2)',
                        '& fieldset': { border: 'none' },
                        '&:hover': {
                          borderColor: 'rgba(157, 80, 187, 0.4)',
                          bgcolor: 'rgba(15, 23, 42, 0.8)',
                        },
                      },
                    }}
                  >
                    <InputLabel sx={{ color: 'text.secondary' }}>Category</InputLabel>
                    <Select
                      value={categoryFilter}
                      label="Category"
                      onChange={(e) => setCategoryFilter(e.target.value)}
                      disabled={loading}
                      sx={{ color: 'text.primary' }}
                    >
                      <MenuItem value="">All</MenuItem>
                      {categories.map((cat) => (
                        <MenuItem key={cat} value={cat}>
                          {cat.charAt(0).toUpperCase() + cat.slice(1)}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Box>

                {/* Quick Examples */}
                {!results.length && !loading && (
                  <Fade in>
                    <Box sx={{ display: 'flex', gap: 1, mt: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
                      {['chair', 'airplane', 'lamp', 'car', 'table'].map((ex) => (
                        <Chip
                          key={ex}
                          label={ex}
                          size="small"
                          onClick={() => { setQuery(ex); handleSearch(ex); }}
                          sx={{ 
                            cursor: 'pointer',
                            bgcolor: 'rgba(157, 80, 187, 0.1)',
                            border: '1px solid rgba(157, 80, 187, 0.2)',
                            '&:hover': {
                              bgcolor: 'rgba(157, 80, 187, 0.2)',
                              borderColor: 'rgba(157, 80, 187, 0.4)',
                            }
                          }}
                        />
                      ))}
                    </Box>
                  </Fade>
                )}
              </>
            ) : (
              <ImageUpload onImageSearch={handleImageSearch} loading={loading} />
            )}
          </Box>

          {/* Loading */}
          {loading && (
            <Box sx={{ textAlign: 'center', py: 8 }}>
              <CircularProgress size={40} />
              <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                Searching...
              </Typography>
            </Box>
          )}

          {/* Error */}
          {error && (
            <Fade in>
              <Typography variant="body2" color="error" sx={{ textAlign: 'center', py: 2 }}>
                {error}
              </Typography>
            </Fade>
          )}

          {/* Analytics Section */}
          {analytics && results.length > 0 && (
            <Fade in timeout={500}>
              <Box>
                <SearchAnalytics analytics={analytics} query={searchedQuery} />
              </Box>
            </Fade>
          )}

          {/* Results - Minimal Cards */}
          {results.length > 0 && (
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
              {results.map((result, index) => (
                <Fade in key={result.id} timeout={300 + index * 200}>
                  <Card 
                    sx={{ 
                      borderRadius: 3,
                      overflow: 'hidden',
                      border: '1px solid rgba(157, 80, 187, 0.2)',
                      bgcolor: 'rgba(15, 23, 42, 0.6)',
                      backdropFilter: 'blur(20px)',
                      transition: 'all 0.3s ease',
                      '&:hover': {
                        borderColor: 'rgba(157, 80, 187, 0.5)',
                        transform: 'translateY(-4px)',
                      }
                    }}
                  >
                    {/* 3D Viewer */}
                    <MeshViewer3D meshPath={result.mesh_path} meshName={result.mesh_name} />

                    {/* Info - Minimal */}
                    <Box sx={{ p: 3 }}>
                      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
                        <Typography variant="h6" fontWeight="400">
                          {result.mesh_name.replace('.off', '')}
                        </Typography>
                        <Chip 
                          label={`#${index + 1}`}
                          size="small"
                          sx={{
                            bgcolor: 'rgba(157, 80, 187, 0.2)',
                            fontWeight: 'bold'
                          }}
                        />
                      </Box>

                      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                        <Chip 
                          label={`${(200 - result.distance).toFixed(0)}%`} 
                          size="small"
                          sx={{
                            bgcolor: 'rgba(16, 185, 129, 0.2)',
                            color: '#10b981',
                            fontWeight: '500'
                          }}
                        />
                        <Chip 
                          label={result.metadata.category} 
                          size="small"
                          variant="outlined"
                          sx={{ 
                            borderColor: 'rgba(157, 80, 187, 0.3)',
                            color: 'text.secondary'
                          }}
                        />
                        <Chip 
                          label={`${result.metadata.vertices} vertices`} 
                          size="small"
                          variant="outlined"
                          sx={{ 
                            borderColor: 'rgba(102, 126, 234, 0.3)',
                            color: 'text.secondary'
                          }}
                        />
                      </Box>
                    </Box>
                  </Card>
                </Fade>
              ))}
            </Box>
          )}

          {/* Empty State */}
          {!loading && !results.length && !error && (
            <Box sx={{ textAlign: 'center', py: 10, opacity: 0.6 }}>
              <Typography variant="body1" color="text.secondary" fontWeight="300">
                Enter a query to begin searching
              </Typography>
            </Box>
          )}

        </Container>
      </Box>
    </ThemeProvider>
  );
}

export default App;
