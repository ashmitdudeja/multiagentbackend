module.exports = {
  port: process.env.PORT || 3000,
  pythonServiceUrl: process.env.PYTHON_SERVICE_URL || 'http://python-service:8000',
  logFile: process.env.LOG_FILE || '/app/logs/audit.json',
  maxTextLength: 50000,
  maxFileSize: 5 * 1024 * 1024 // 5MB
};