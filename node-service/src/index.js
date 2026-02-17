const express = require('express');
const cors = require('cors');
const multer = require('multer');
const config = require('./config');
const pythonClient = require('./pythonClient');
const auditLogger = require('./auditLogger');

const app = express();

// Middleware
app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true, limit: '10mb' }));

// Configure multer for file uploads
const upload = multer({
  storage: multer.memoryStorage(),
  limits: {
    fileSize: config.maxFileSize
  }
});

// Root endpoint
app.get('/', (req, res) => {
  res.json({
    service: 'Compliance Checker Orchestrator',
    version: '1.0.0',
    status: 'running',
    endpoints: {
      analyzeText: 'POST /analyze/text',
      analyzeDocument: 'POST /analyze/document',
      health: 'GET /health'
    }
  });
});

// Health check endpoint
app.get('/health', async (req, res) => {
  const pythonHealth = await pythonClient.healthCheck();
  
  res.json({
    status: 'healthy',
    orchestrator: 'running',
    pythonService: pythonHealth
  });
});

// Analyze text endpoint
app.post('/analyze/text', async (req, res) => {
  const startTime = Date.now();
  
  try {
    const { text, custom_rules, use_default_rules = true } = req.body;
    
    // Validation
    if (!text || typeof text !== 'string') {
      return res.status(400).json({
        error: 'Invalid request',
        message: 'Text field is required and must be a string'
      });
    }
    
    if (text.length === 0) {
      return res.status(400).json({
        error: 'Invalid request',
        message: 'Text cannot be empty'
      });
    }
    
    if (text.length > config.maxTextLength) {
      return res.status(400).json({
        error: 'Invalid request',
        message: `Text exceeds maximum length of ${config.maxTextLength} characters`
      });
    }
    
    // Validate custom_rules if provided
    if (custom_rules && !Array.isArray(custom_rules)) {
      return res.status(400).json({
        error: 'Invalid request',
        message: 'custom_rules must be an array'
      });
    }
    
    // Call Python AI service
    const result = await pythonClient.analyzeText(text, custom_rules, use_default_rules);
    
    // Log audit entry
    await auditLogger.log({
      type: 'text_analysis',
      textLength: text.length,
      result: result.status,
      violations: result.violations,
      confidence: result.confidence,
      customRulesCount: custom_rules ? custom_rules.length : 0,
      useDefaultRules: use_default_rules,
      rulesApplied: result.rules_applied,
      processingTime: Date.now() - startTime
    });
    
    // Return result
    res.json(result);
    
  } catch (error) {
    console.error('Text analysis error:', error);
    
    await auditLogger.log({
      type: 'text_analysis',
      error: error.message,
      processingTime: Date.now() - startTime
    });
    
    res.status(500).json({
      error: 'Analysis failed',
      message: error.message
    });
  }
});

// Analyze document endpoint
app.post('/analyze/document', upload.single('document'), async (req, res) => {
  const startTime = Date.now();
  
  try {
    if (!req.file) {
      return res.status(400).json({
        error: 'Invalid request',
        message: 'Document file is required'
      });
    }
    
    const file = req.file;
    
    // Extract custom_rules from form data if provided
    let customRules = null;
    let useDefaultRules = true;
    
    if (req.body.custom_rules) {
      try {
        customRules = JSON.parse(req.body.custom_rules);
      } catch (e) {
        return res.status(400).json({
          error: 'Invalid request',
          message: 'custom_rules must be valid JSON'
        });
      }
    }
    
    if (req.body.use_default_rules !== undefined) {
      useDefaultRules = req.body.use_default_rules === 'true';
    }
    
    // Extract text from document
    let text;
    
    // Support plain text files
    if (file.mimetype === 'text/plain' || 
        file.originalname.endsWith('.txt')) {
      text = file.buffer.toString('utf8');
    } else {
      return res.status(400).json({
        error: 'Unsupported file type',
        message: 'Only .txt files are supported in this version'
      });
    }
    
    if (text.length === 0) {
      return res.status(400).json({
        error: 'Invalid document',
        message: 'Document appears to be empty'
      });
    }
    
    // Call Python AI service
    const result = await pythonClient.analyzeText(text, customRules, useDefaultRules);
    
    // Log audit entry
    await auditLogger.log({
      type: 'document_analysis',
      filename: file.originalname,
      fileSize: file.size,
      mimeType: file.mimetype,
      textLength: text.length,
      result: result.status,
      violations: result.violations,
      confidence: result.confidence,
      customRulesCount: customRules ? customRules.length : 0,
      useDefaultRules: useDefaultRules,
      rulesApplied: result.rules_applied,
      processingTime: Date.now() - startTime
    });
    
    // Return result
    res.json({
      ...result,
      document: {
        filename: file.originalname,
        size: file.size,
        type: file.mimetype
      }
    });
    
  } catch (error) {
    console.error('Document analysis error:', error);
    
    await auditLogger.log({
      type: 'document_analysis',
      error: error.message,
      processingTime: Date.now() - startTime
    });
    
    res.status(500).json({
      error: 'Analysis failed',
      message: error.message
    });
  }
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error('Unhandled error:', err);
  res.status(500).json({
    error: 'Internal server error',
    message: err.message
  });
});

// Start server
const PORT = config.port;
app.listen(PORT, '0.0.0.0', () => {
  console.log(`
╔═══════════════════════════════════════════════════════════╗
║   Compliance Checker Orchestrator                         ║
╠═══════════════════════════════════════════════════════════╣
║   Status: Running                                         ║
║   Port: ${PORT}                                              ║
║   Python Service: ${config.pythonServiceUrl}              ║
╚═══════════════════════════════════════════════════════════╝
  `);
});

module.exports = app;