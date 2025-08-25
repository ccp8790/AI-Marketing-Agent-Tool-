# 🚀 Streamlit BI Tool

A comprehensive Business Intelligence dashboard built with Streamlit that integrates multiple data sources and provides AI-powered analytics using Google Gemini.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Google Analytics](https://img.shields.io/badge/Google%20Analytics-E37400?style=for-the-badge&logo=google-analytics&logoColor=white)
![HubSpot](https://img.shields.io/badge/HubSpot-FF7A59?style=for-the-badge&logo=hubspot&logoColor=white)

## ✨ Features

### 📊 Multiple Data Sources
- **📁 File Upload**: CSV/Excel file analysis
- **🔗 HubSpot CRM**: Contacts, Deals, and Companies data
- **📈 Google Analytics 4**: Website analytics and performance metrics

### 🤖 AI-Powered Analytics
- **Google Gemini Integration**: Advanced AI analysis and insights
- **Natural Language Queries**: Ask questions in plain English
- **Code Generation**: Automatic Python code creation for analysis
- **Dynamic Visualizations**: AI-generated charts and graphs
- **Business Insights**: Automated interpretation of results

### 📋 Comprehensive Analysis Tabs
- **Data Overview**: Quick statistics and data preview
- **Visualizations**: Interactive charts and plots
- **Statistical Analysis**: Correlation matrices and distributions
- **AI Insights**: Automated business intelligence

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd streamlit_bi_tool
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Configuration
Create the secrets configuration file:
```bash
mkdir -p .streamlit
```

Create `.streamlit/secrets.toml` with your API credentials (see Configuration section below).

**⚠️ IMPORTANT SECURITY NOTE**: The `secrets.toml` file is already excluded from Git via `.gitignore` to protect your credentials.

## 🔧 Configuration

### API Keys Setup

**🔒 Using the Template:**
1. Copy `.streamlit/secrets.toml.template` to `.streamlit/secrets.toml`
2. Replace all placeholder values with your actual credentials
3. The actual `secrets.toml` file is ignored by Git for security

Create `.streamlit/secrets.toml` file with the following structure:

```toml
# Google Gemini AI Configuration
GEMINI_API_KEY = "your_gemini_api_key_here"

# HubSpot API Configuration  
HUBSPOT_API_KEY = "your_hubspot_private_app_token_here"

# Google Analytics 4 Configuration
GA4_PROPERTY_ID = "your_ga4_property_id_here"

[gcp_service_account]
type = "service_account"
project_id = "your_project_id"
private_key_id = "your_private_key_id"
private_key = "-----BEGIN PRIVATE KEY-----\nyour_private_key_here\n-----END PRIVATE KEY-----\n"
client_email = "your_service_account@your_project.iam.gserviceaccount.com"
client_id = "your_client_id"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "https://www.googleapis.com/robot/v1/metadata/x509/your_service_account"
universe_domain = "googleapis.com"
```

### 🔑 Getting API Keys

#### Google Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key to your secrets file

#### HubSpot Private App Token
1. Go to HubSpot Settings → Integrations → Private Apps
2. Create a new private app
3. Generate and copy the token

#### Google Analytics 4 Setup
1. **Create Service Account**: Go to [Google Cloud Console](https://console.cloud.google.com/)
2. **Enable GA4 API**: Enable Google Analytics Data API
3. **Download Credentials**: Get service account JSON file
4. **Grant GA4 Access**: Add service account email to your GA4 property with Viewer permissions
5. **Get Property ID**: Find in GA4 Admin → Property Settings

## 🚀 Usage

### Start the Application
```bash
streamlit run app.py
```

The dashboard will be available at `http://localhost:8501`

### 📊 Using Different Data Sources

#### 1. File Upload
- Click "📁 Upload File" in the sidebar
- Upload CSV or Excel files
- Explore data through various analysis tabs

#### 2. HubSpot CRM
- Select "🔗 HubSpot CRM" in the sidebar
- Choose data type (Contacts, Deals, Companies)
- Set record limit and fetch data

#### 3. Google Analytics 4
- Select "📊 Google Analytics 4" in the sidebar
- Choose analysis type:
  - **Overview**: Sessions, users, page views
  - **Traffic Sources**: Source/medium analysis
  - **Content Performance**: Page-level metrics
- Select date range and fetch data

### 🤖 AI-Powered Analysis

1. **Load Data** from any source
2. **Ask Questions** in the text input field:
   - *"What are the top 5 countries by sessions?"*
   - *"Show me the correlation between bounce rate and session duration"*
   - *"Create a visualization of deals by stage"*
3. **Click "Generate Answer"** to get AI analysis
4. **Review Results**: Generated code, visualizations, and insights

## 📁 Project Structure

```
streamlit_bi_tool/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── .streamlit/
│   └── secrets.toml               # API credentials (create this)
├── sample_hubspot_contacts.csv    # Sample HubSpot contacts data
├── sample_hubspot_deals.csv       # Sample HubSpot deals data
├── sample_ga4_analytics.csv       # Sample GA4 analytics data
└── Sample - Superstore.csv        # Sample business dataset
```

## 📊 Sample Data

The project includes sample datasets for testing:

- **sample_hubspot_contacts.csv**: 10 realistic contact records
- **sample_hubspot_deals.csv**: 10 sales deals with various stages
- **sample_ga4_analytics.csv**: 20 website analytics records
- **Sample - Superstore.csv**: Comprehensive business dataset

You can use these files to test the dashboard functionality without connecting to live APIs.

## 🔧 Dependencies

Key libraries used:
- `streamlit>=1.28.0` - Web application framework
- `pandas>=2.0.0` - Data manipulation
- `matplotlib>=3.7.0` - Static plotting
- `seaborn>=0.12.0` - Statistical visualizations
- `plotly>=5.17.0` - Interactive plots
- `google-generativeai>=0.3.0` - Google Gemini AI
- `hubspot-api-client>=7.0.0` - HubSpot integration
- `google-analytics-data>=0.18.0` - GA4 integration

## 🐛 Troubleshooting

### Common Issues

#### 1. **"GA4 credentials not configured"**
- Ensure `GA4_PROPERTY_ID` is outside the `[gcp_service_account]` section in secrets.toml
- Restart Streamlit after updating secrets

#### 2. **"Google Analytics Data API has not been used"**
- Enable the Google Analytics Data API in Google Cloud Console
- Wait 2-3 minutes for activation

#### 3. **"User does not have sufficient permissions"**
- Add service account email to GA4 property with Viewer permissions
- Wait 5-10 minutes for permissions to propagate

#### 4. **"Field users is not a valid metric"**
- GA4 API uses different metric names than Universal Analytics
- The code uses `newUsers` instead of `users`

#### 5. **Encoding Errors on File Upload**
- The app automatically tries multiple encodings (utf-8, latin-1, windows-1252)
- If issues persist, save your file with UTF-8 encoding

### 🔍 Debug Mode

To see detailed error messages:
```bash
streamlit run app.py --logger.level=debug
```

## 🔐 Security Best Practices

### 🚫 What's Protected by .gitignore
- `.streamlit/secrets.toml` - Your actual API credentials
- All `.env` files - Environment variables
- `credentials.json` - Service account files
- Any files ending with `_key.txt`, `_token.txt`, `_secret.txt`

### ✅ Safe to Commit
- `.streamlit/secrets.toml.template` - Template without real credentials
- `app.py` - Main application code
- `requirements.txt` - Dependencies
- Sample data files - No sensitive information

### 🛡️ Security Checklist
- [ ] Never commit actual API keys or tokens
- [ ] Use the template file for sharing project structure
- [ ] Regularly rotate your API keys
- [ ] Use environment-specific secrets for different deployments
- [ ] Review `.gitignore` before pushing to public repositories

### 🚨 If You Accidentally Committed Secrets
1. **Immediately rotate all affected API keys**
2. **Remove secrets from Git history**: Use `git filter-branch` or BFG Repo-Cleaner
3. **Force push the cleaned repository**
4. **Update your secrets.toml with new credentials**

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter issues:
1. Check the Troubleshooting section
2. Verify your API credentials
3. Ensure all dependencies are installed
4. Check Streamlit logs for error details

## 🔮 Future Enhancements

- [ ] Additional data source integrations
- [ ] Advanced visualization options
- [ ] Scheduled report generation
- [ ] Data export functionality
- [ ] User authentication
- [ ] Dashboard sharing capabilities

---

**Built with ❤️ using Streamlit and powered by Google Gemini AI** 