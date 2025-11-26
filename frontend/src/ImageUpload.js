import React, { useState } from 'react';
import { Box, Paper, Typography, Button, IconButton } from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import CloseIcon from '@mui/icons-material/Close';
import ImageIcon from '@mui/icons-material/Image';

function ImageUpload({ onImageSearch, loading }) {
  const [selectedImage, setSelectedImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const handleFile = (file) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedImage(file);
      
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleSearch = () => {
    if (selectedImage) {
      onImageSearch(selectedImage);
    }
  };

  const handleClear = () => {
    setSelectedImage(null);
    setPreview(null);
  };

  return (
    <Box>
      {!preview ? (
        <Paper
          sx={{
            p: 4,
            textAlign: 'center',
            bgcolor: 'rgba(15, 23, 42, 0.6)',
            backdropFilter: 'blur(20px)',
            border: dragActive 
              ? '2px dashed #9D50BB' 
              : '2px dashed rgba(157, 80, 187, 0.3)',
            borderRadius: 3,
            cursor: 'pointer',
            transition: 'all 0.3s ease',
            '&:hover': {
              borderColor: 'rgba(157, 80, 187, 0.5)',
              bgcolor: 'rgba(15, 23, 42, 0.8)',
            }
          }}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => document.getElementById('image-upload-input').click()}
        >
          <input
            id="image-upload-input"
            type="file"
            accept="image/*"
            onChange={handleFileInput}
            style={{ display: 'none' }}
          />
          
          <CloudUploadIcon sx={{ fontSize: 48, color: '#667eea', mb: 2 }} />
          
          <Typography variant="h6" fontWeight="400" gutterBottom>
            Upload an Image
          </Typography>
          
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Drag and drop or click to browse
          </Typography>
          
          <Typography variant="caption" color="text.secondary">
            Supports: JPG, PNG, WebP
          </Typography>
        </Paper>
      ) : (
        <Paper
          sx={{
            p: 3,
            bgcolor: 'rgba(15, 23, 42, 0.6)',
            backdropFilter: 'blur(20px)',
            border: '1px solid rgba(157, 80, 187, 0.3)',
            borderRadius: 3,
          }}
        >
          <Box sx={{ position: 'relative' }}>
            <IconButton
              size="small"
              onClick={handleClear}
              sx={{
                position: 'absolute',
                top: -8,
                right: -8,
                bgcolor: 'rgba(239, 68, 68, 0.8)',
                color: 'white',
                '&:hover': {
                  bgcolor: 'rgba(239, 68, 68, 1)',
                }
              }}
            >
              <CloseIcon fontSize="small" />
            </IconButton>
            
            <Box
              component="img"
              src={preview}
              alt="Preview"
              sx={{
                width: '100%',
                maxHeight: 300,
                objectFit: 'contain',
                borderRadius: 2,
                mb: 2,
              }}
            />
            
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
              <ImageIcon sx={{ color: '#667eea', fontSize: 20 }} />
              <Typography variant="body2" color="text.secondary">
                {selectedImage.name}
              </Typography>
            </Box>
            
            <Button
              fullWidth
              variant="contained"
              onClick={handleSearch}
              disabled={loading}
              sx={{
                py: 1.5,
                borderRadius: 2,
                textTransform: 'none',
                background: 'linear-gradient(135deg, #667eea 0%, #9D50BB 100%)',
                '&:hover': {
                  background: 'linear-gradient(135deg, #5568d3 0%, #8642a4 100%)',
                }
              }}
            >
              {loading ? 'Searching...' : 'Find Similar 3D Models'}
            </Button>
          </Box>
        </Paper>
      )}
    </Box>
  );
}

export default ImageUpload;

