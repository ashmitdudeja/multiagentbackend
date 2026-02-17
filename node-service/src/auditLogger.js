const fs = require('fs').promises;
const path = require('path');
const config = require('./config');

class AuditLogger {
  constructor() {
    this.logFile = config.logFile;
    this.ensureLogFile();
  }

  async ensureLogFile() {
    try {
      const dir = path.dirname(this.logFile);
      await fs.mkdir(dir, { recursive: true });
      
      // Create file if it doesn't exist
      try {
        await fs.access(this.logFile);
      } catch {
        await fs.writeFile(this.logFile, JSON.stringify([], null, 2));
      }
    } catch (error) {
      console.error('Error ensuring log file:', error);
    }
  }

  async log(entry) {
    try {
      const logs = await this.readLogs();
      
      const logEntry = {
        timestamp: new Date().toISOString(),
        id: this.generateId(),
        ...entry
      };
      
      logs.push(logEntry);
      
      // Keep only last 1000 entries
      if (logs.length > 1000) {
        logs.shift();
      }
      
      await fs.writeFile(this.logFile, JSON.stringify(logs, null, 2));
      
      return logEntry;
    } catch (error) {
      console.error('Error writing audit log:', error);
      return null;
    }
  }

  async readLogs() {
    try {
      const data = await fs.readFile(this.logFile, 'utf8');
      return JSON.parse(data);
    } catch (error) {
      return [];
    }
  }

  generateId() {
    return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }
}

module.exports = new AuditLogger();