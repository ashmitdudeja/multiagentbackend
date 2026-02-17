const axios = require('axios');
const config = require('./config');

class PythonServiceClient {
  constructor() {
    this.baseUrl = config.pythonServiceUrl;
    this.timeout = 60000; // 60 seconds
  }

  async analyzeText(text, customRules = null, useDefaultRules = true) {
    try {
      console.log(`Calling Python AI service at ${this.baseUrl}/analyze`);
      
      const payload = {
        text,
        use_default_rules: useDefaultRules
      };
      
      if (customRules && customRules.length > 0) {
        payload.custom_rules = customRules;
        console.log(`Using ${customRules.length} custom rule(s)`);
      }
      
      const response = await axios.post(
        `${this.baseUrl}/analyze`,
        payload,
        {
          timeout: this.timeout,
          headers: {
            'Content-Type': 'application/json'
          }
        }
      );
      
      return response.data;
    } catch (error) {
      console.error('Error calling Python service:', error.message);
      
      if (error.response) {
        throw new Error(`Python service error: ${error.response.data.detail || error.response.statusText}`);
      } else if (error.request) {
        throw new Error('Python service is not reachable. Please ensure it is running.');
      } else {
        throw new Error(`Request setup error: ${error.message}`);
      }
    }
  }

  async healthCheck() {
    try {
      const response = await axios.get(`${this.baseUrl}/health`, {
        timeout: 5000
      });
      return response.data;
    } catch (error) {
      return { status: 'unhealthy', error: error.message };
    }
  }
}

module.exports = new PythonServiceClient();