import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import google.generativeai as genai

# HubSpot imports
try:
    import hubspot
    from hubspot.crm.contacts import BasicApi as ContactsApi
    from hubspot.crm.deals import BasicApi as DealsApi
    from hubspot.crm.companies import BasicApi as CompaniesApi
    HUBSPOT_AVAILABLE = True
except ImportError:
    HUBSPOT_AVAILABLE = False

# Google Analytics 4 imports
try:
    from google.analytics.data_v1beta import BetaAnalyticsDataClient
    from google.analytics.data_v1beta.types import RunReportRequest, Dimension, Metric, DateRange
    from google.oauth2 import service_account
    GA4_AVAILABLE = True
except ImportError:
    GA4_AVAILABLE = False

# Function to create detailed prompts for LLM
def create_prompt(df, question):
    """
    Create a detailed prompt for the LLM to analyze data.
    
    Args:
        df (pandas.DataFrame): The dataframe to analyze
        question (str): The user's question about the data
    
    Returns:
        str: Complete prompt string for the LLM
    """
    # Get dataframe schema information
    schema_info = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        non_null_count = df[col].count()
        total_count = len(df)
        schema_info.append(f"  - {col}: {dtype} ({non_null_count}/{total_count} non-null)")
    
    schema_string = "\n".join(schema_info)
    
    # Construct the detailed prompt
    prompt = f"""You are an expert Python data analyst. You have been given a pandas DataFrame named `df` to analyze.

DATAFRAME SCHEMA:
The DataFrame `df` has {len(df)} rows and {len(df.columns)} columns with the following structure:
{schema_string}

SAMPLE DATA (first 3 rows):
{df.head(3).to_string()}

USER QUESTION:
{question}

INSTRUCTIONS:
1. Generate ONLY Python code to answer the user's question
2. The DataFrame is already loaded and available as `df`
3. You can use pandas, numpy, matplotlib, seaborn, plotly, re, datetime, and math for analysis
4. If your analysis produces a final result (summary statistics, filtered data, etc.), store it in a variable named `result_df`
5. If you create visualizations, ALWAYS store matplotlib figure objects in variables named `fig`, `fig2`, `fig3`, etc.
6. For matplotlib plots, use `fig = plt.gcf()` after creating each plot to capture the figure
7. Do not use plt.show() - just create and store the figures
8. Do not include any explanatory text, comments, or markdown - just pure Python code
9. Make sure your code is executable and will run without errors
10. Import any required libraries at the beginning of your code

Generate the Python code now:"""

    return prompt

# HubSpot API integration functions
def get_hubspot_data(data_type="contacts", limit=100):
    """Fetch data from HubSpot CRM"""
    if not HUBSPOT_AVAILABLE:
        st.error("HubSpot API client not installed. Please install it using: pip install hubspot-api-client")
        return None
        
    try:
        # Check if API key is configured
        if "HUBSPOT_API_KEY" not in st.secrets:
            st.error("HubSpot API key not found in secrets. Please add HUBSPOT_API_KEY to your secrets.")
            return None
            
        client = hubspot.Client.create(access_token=st.secrets["HUBSPOT_API_KEY"])
        
        if data_type == "contacts":
            # Get contacts with properties
            properties = ["email", "firstname", "lastname", "company", "jobtitle", "phone", "createdate", "lastmodifieddate"]
            api_response = client.crm.contacts.basic_api.get_page(
                limit=limit,
                properties=properties
            )
            
            data = []
            for contact in api_response.results:
                contact_data = {
                    'id': contact.id,
                    'created_date': contact.created_at
                }
                # Add all properties
                if contact.properties:
                    for prop in properties:
                        contact_data[prop] = contact.properties.get(prop, '')
                data.append(contact_data)
                
            return pd.DataFrame(data)
            
        elif data_type == "deals":
            # Get deals with properties
            properties = ["dealname", "amount", "dealstage", "pipeline", "closedate", "createdate", "hubspot_owner_id"]
            api_response = client.crm.deals.basic_api.get_page(
                limit=limit,
                properties=properties
            )
            
            data = []
            for deal in api_response.results:
                deal_data = {
                    'id': deal.id,
                    'created_date': deal.created_at
                }
                # Add all properties
                if deal.properties:
                    for prop in properties:
                        deal_data[prop] = deal.properties.get(prop, '')
                data.append(deal_data)
                
            return pd.DataFrame(data)
            
        elif data_type == "companies":
            # Get companies with properties
            properties = ["name", "domain", "industry", "city", "state", "country", "numberofemployees", "createdate"]
            api_response = client.crm.companies.basic_api.get_page(
                limit=limit,
                properties=properties
            )
            
            data = []
            for company in api_response.results:
                company_data = {
                    'id': company.id,
                    'created_date': company.created_at
                }
                # Add all properties
                if company.properties:
                    for prop in properties:
                        company_data[prop] = company.properties.get(prop, '')
                data.append(company_data)
                
            return pd.DataFrame(data)
            
    except Exception as e:
        st.error(f"HubSpot API Error: {str(e)}")
        return None

# Google Analytics 4 API integration function
def get_ga4_data(start_date="30daysAgo", end_date="today", metrics_type="overview"):
    """Fetch data from Google Analytics 4"""
    if not GA4_AVAILABLE:
        st.error("Google Analytics Data API not installed. Please install it using: pip install google-analytics-data")
        return None
        
    try:
        # Check if credentials are configured
        if "gcp_service_account" not in st.secrets or "GA4_PROPERTY_ID" not in st.secrets:
            st.error("GA4 credentials not found in secrets. Please add gcp_service_account and GA4_PROPERTY_ID.")
            return None
            
        if st.secrets["GA4_PROPERTY_ID"] == "your_ga4_property_id_here":
            st.error("Please add your actual GA4 Property ID to secrets.toml")
            return None
            
        # Create credentials from secrets
        credentials = service_account.Credentials.from_service_account_info(
            st.secrets["gcp_service_account"]
        )
        
        client = BetaAnalyticsDataClient(credentials=credentials)
        
        # Define different metric sets based on analysis type
        if metrics_type == "overview":
            dimensions = [
                Dimension(name="date"),
                Dimension(name="country"),
                Dimension(name="deviceCategory")
            ]
            metrics = [
                Metric(name="sessions"),
                Metric(name="newUsers"),
                Metric(name="screenPageViews"),
                Metric(name="bounceRate"),
                Metric(name="averageSessionDuration")
            ]
        elif metrics_type == "traffic_sources":
            dimensions = [
                Dimension(name="date"),
                Dimension(name="sessionSourceMedium"),
                Dimension(name="sessionCampaignName")
            ]
            metrics = [
                Metric(name="sessions"),
                Metric(name="newUsers"),
                Metric(name="conversions")
            ]
        elif metrics_type == "content":
            dimensions = [
                Dimension(name="date"),
                Dimension(name="pagePath"),
                Dimension(name="pageTitle")
            ]
            metrics = [
                Metric(name="screenPageViews"),
                Metric(name="userEngagementDuration"),
                Metric(name="sessions")
            ]
        
        request = RunReportRequest(
            property=f"properties/{st.secrets['GA4_PROPERTY_ID']}",
            dimensions=dimensions,
            metrics=metrics,
            date_ranges=[DateRange(start_date=start_date, end_date=end_date)]
        )
        
        response = client.run_report(request)
        
        # Convert to DataFrame
        data = []
        for row in response.rows:
            row_data = {}
            
            # Add dimensions
            for i, dimension in enumerate(dimensions):
                row_data[dimension.name] = row.dimension_values[i].value
            
            # Add metrics
            for i, metric in enumerate(metrics):
                try:
                    # Handle different metric types
                    if metric.name in ["bounceRate", "averageSessionDuration", "averageTimeOnPage", "exitRate"]:
                        row_data[metric.name] = float(row.metric_values[i].value)
                    else:
                        row_data[metric.name] = int(row.metric_values[i].value)
                except (ValueError, IndexError):
                    row_data[metric.name] = 0
            
            data.append(row_data)
        
        df = pd.DataFrame(data)
        
        # Convert date column to datetime if present
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            
        return df
        
    except Exception as e:
        st.error(f"GA4 API Error: {str(e)}")
        return None

# Function to get interpretation of analysis results
def get_interpretation(result_df):
    """
    Create a prompt for interpreting analysis results.
    
    Args:
        result_df (pandas.DataFrame): The result dataframe to interpret
    
    Returns:
        str: Prompt for interpreting the results
    """
    # Get basic info about the result
    result_info = f"""
    Result DataFrame Information:
    - Shape: {result_df.shape[0]} rows × {result_df.shape[1]} columns
    - Columns: {', '.join(result_df.columns.tolist())}
    
    Data Sample (first 5 rows):
    {result_df.head().to_string()}
    
    Data Types:
    {result_df.dtypes.to_string()}
    """
    
    if len(result_df) > 5:
        result_info += f"\n\nLast 3 rows:\n{result_df.tail(3).to_string()}"
    
    interpretation_prompt = f"""You are a business intelligence expert. Please provide a clear, insightful interpretation of the following analysis results:

{result_info}

Please provide:
1. Key insights from the data
2. What these results mean in business terms
3. Notable patterns or trends
4. Actionable recommendations based on these findings
5. Any important observations about the data quality or limitations

Keep your response clear, concise, and focused on business value. Write in a professional but accessible tone."""

    return interpretation_prompt

# Configure Google Generative AI
try:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
    # Updated to Gemini 2.5 Flash-Lite - latest lightweight model
    model = genai.GenerativeModel('gemini-2.5-flash-lite')
    st.session_state.ai_configured = True
except KeyError:
    st.session_state.ai_configured = False
    st.session_state.ai_error = "GEMINI_API_KEY not found in Streamlit secrets"
except Exception as e:
    st.session_state.ai_configured = False
    st.session_state.ai_error = f"Error configuring Gemini AI: {str(e)}"

# Configure the Streamlit page
st.set_page_config(
    page_title="BI Analytics Tool",
    page_icon="📊",
    layout="wide"
)

# Main title
st.title("📊 Business Intelligence Analytics Tool")
st.markdown("Upload your data and get instant insights with AI-powered analysis")

# Sidebar for configuration
st.sidebar.header("Configuration")

# Data Source Selection
st.sidebar.subheader("📊 Data Sources")

data_source = st.sidebar.radio(
    "Select Data Source:",
    ["📁 Upload File", "🔗 HubSpot CRM", "📊 Google Analytics 4"],
    index=0
)

if data_source == "📁 Upload File":
    # File uploader
    uploaded_file = st.sidebar.file_uploader(
        "Choose a CSV or Excel file",
        type=['csv', 'xlsx', 'xls']
    )
else:
    uploaded_file = None

# HubSpot Data Source
if data_source == "🔗 HubSpot CRM":
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔗 HubSpot Configuration")
    
    # Check HubSpot availability
    if not HUBSPOT_AVAILABLE:
        st.sidebar.error("❌ HubSpot client not installed")
        st.sidebar.info("Run: pip install hubspot-api-client")
    elif "HUBSPOT_API_KEY" not in st.secrets or st.secrets["HUBSPOT_API_KEY"] == "your_hubspot_api_token_here":
        st.sidebar.error("❌ HubSpot API key not configured")
        st.sidebar.info("Add your HubSpot API token to secrets.toml")
    else:
        st.sidebar.success("✅ HubSpot API Ready")
        
        # HubSpot data type selection
        hubspot_data_type = st.sidebar.selectbox(
            "Select HubSpot Data:",
            ["contacts", "deals", "companies"]
        )
        
        # Number of records to fetch
        record_limit = st.sidebar.slider(
            "Number of records:",
            min_value=10,
            max_value=500,
            value=100,
            step=10
        )
        
        # Fetch button
        if st.sidebar.button("🔄 Fetch HubSpot Data", type="primary"):
            with st.spinner(f"Fetching {hubspot_data_type} from HubSpot..."):
                df = get_hubspot_data(hubspot_data_type, record_limit)
                if df is not None and not df.empty:
                    # Store in session state
                    st.session_state.df = df
                    st.session_state.data_loaded = True
                    st.success(f"✅ Successfully loaded {len(df)} {hubspot_data_type} from HubSpot!")
                elif df is not None and df.empty:
                    st.warning(f"No {hubspot_data_type} found in your HubSpot account.")
                else:
                    st.error("Failed to fetch data from HubSpot.")

# Google Analytics 4 Data Source
if data_source == "📊 Google Analytics 4":
    st.sidebar.markdown("---")
    st.sidebar.subheader("📊 GA4 Configuration")
    
    # Check GA4 availability
    if not GA4_AVAILABLE:
        st.sidebar.error("❌ GA4 client not installed")
        st.sidebar.info("Run: pip install google-analytics-data")
    elif "gcp_service_account" not in st.secrets or "GA4_PROPERTY_ID" not in st.secrets:
        st.sidebar.error("❌ GA4 credentials not configured")
        st.sidebar.info("Add GA4 credentials to secrets.toml")
    elif st.secrets["GA4_PROPERTY_ID"] == "your_ga4_property_id_here":
        st.sidebar.error("❌ GA4 Property ID not set")
        st.sidebar.info("Add your GA4 Property ID to secrets.toml")
    else:
        st.sidebar.success("✅ GA4 API Ready")
        
        # GA4 metrics type selection
        metrics_type = st.sidebar.selectbox(
            "Select Analysis Type:",
            ["overview", "traffic_sources", "content"]
        )
        
        # Date range selection
        col1, col2 = st.sidebar.columns(2)
        with col1:
            start_date = st.date_input(
                "Start Date", 
                value=pd.Timestamp.now() - pd.Timedelta(days=30)
            )
        with col2:
            end_date = st.date_input(
                "End Date", 
                value=pd.Timestamp.now() - pd.Timedelta(days=1)
            )
        
        # Fetch button
        if st.sidebar.button("📈 Fetch GA4 Data", type="primary"):
            with st.spinner(f"Fetching {metrics_type} data from Google Analytics..."):
                df = get_ga4_data(
                    start_date=start_date.strftime("%Y-%m-%d"),
                    end_date=end_date.strftime("%Y-%m-%d"),
                    metrics_type=metrics_type
                )
                if df is not None and not df.empty:
                    # Store in session state
                    st.session_state.df = df
                    st.session_state.data_loaded = True
                    st.success(f"✅ Successfully loaded {len(df)} records from GA4!")
                elif df is not None and df.empty:
                    st.warning("No data found in your GA4 property for the selected date range.")
                else:
                    st.error("Failed to fetch data from GA4.")

# AI configuration status in sidebar
st.sidebar.subheader("🤖 AI Analysis")
if st.session_state.ai_configured:
    st.sidebar.success("✅ Gemini AI Ready")
else:
    st.sidebar.error("❌ AI Not Configured")
    st.sidebar.info("Add GEMINI_API_KEY to secrets")

# Conversational BI Section
st.subheader("🤖 Ask Questions About Your Data")

# Show AI configuration status
if st.session_state.ai_configured:
    st.success("✅ Gemini AI is configured and ready!")
else:
    st.error(f"❌ AI Configuration Error: {st.session_state.ai_error}")
    st.info("💡 To enable AI features, add your Gemini API key to Streamlit secrets as 'GEMINI_API_KEY'")

# Show data loading status
if hasattr(st.session_state, 'data_loaded') and st.session_state.data_loaded:
    st.info(f"📊 Dataset loaded: {len(st.session_state.df)} rows × {len(st.session_state.df.columns)} columns")
else:
    st.warning("📤 Please upload a dataset or load sample data to start asking questions")

user_question = st.text_input("Ask a question about the data:")

# Generate Answer button
if st.button("Generate Answer"):
    if user_question:
        if st.session_state.ai_configured:
            try:
                with st.spinner("🤖 Generating AI-powered answer..."):
                    if hasattr(st.session_state, 'data_loaded') and st.session_state.data_loaded:
                        # 1. Call create_prompt function with dataframe and user question
                        prompt = create_prompt(st.session_state.df, user_question)
                        
                        # 2. Use model.generate_content() to send prompt to Gemini API
                        response = model.generate_content(prompt)
                        
                        # 3. Clean response text to remove markdown backticks
                        code_text = response.text
                        if code_text.startswith("```python"):
                            code_text = code_text[9:]  # Remove ```python
                        if code_text.startswith("```"):
                            code_text = code_text[3:]   # Remove ```
                        if code_text.endswith("```"):
                            code_text = code_text[:-3]  # Remove trailing ```
                        code_text = code_text.strip()
                        
                        # 4. Display the generated code using st.code()
                        st.success("🤖 AI Generated Code:")
                        st.code(code_text, language="python")
                        
                        # 5. Execute the generated code with try/except block
                        try:
                            # 6. Use local_vars dictionary to capture output variables
                            import re
                            import datetime
                            import math
                            local_vars = {
                                'df': st.session_state.df.copy(),  # Provide df to the execution context
                                'pd': pd,
                                'np': np,
                                'plt': plt,
                                'sns': sns,
                                'px': px,
                                'go': go,
                                're': re,  # Add regex module for text processing
                                'datetime': datetime,  # Add datetime for date operations
                                'math': math  # Add math for mathematical operations
                            }
                            
                            # Clear any existing matplotlib figures
                            plt.close('all')
                            
                            # Execute the code
                            exec(code_text, globals(), local_vars)
                            
                            # 7. Check if result_df or fig were created in local_vars
                            results_displayed = False
                            dataframes_found = []
                            figures_found = []
                            
                            # Collect all dataframes and figures
                            for var_name, var_value in local_vars.items():
                                if isinstance(var_value, pd.DataFrame) and var_name not in ['df']:
                                    dataframes_found.append((var_name, var_value))
                                elif hasattr(var_value, 'savefig'):  # Check if it's a matplotlib figure
                                    figures_found.append((var_name, var_value))
                            
                            # Also check for current matplotlib figures that might not be stored in variables
                            current_figs = plt.get_fignums()
                            if current_figs and not figures_found:
                                for fig_num in current_figs:
                                    fig = plt.figure(fig_num)
                                    figures_found.append((f"figure_{fig_num}", fig))
                            
                            # 8. Display the most relevant result dataframe
                            if dataframes_found:
                                # Prioritize non-result_df dataframes, then result_df
                                main_result = None
                                main_result_name = None
                                
                                # First, look for non-result_df dataframes
                                for var_name, df_result in dataframes_found:
                                    if var_name != 'result_df':
                                        main_result = df_result
                                        main_result_name = var_name
                                        break
                                
                                # If no non-result_df found, use result_df
                                if main_result is None:
                                    for var_name, df_result in dataframes_found:
                                        if var_name == 'result_df':
                                            main_result = df_result
                                            main_result_name = var_name
                                            break
                                
                                # Display the main result
                                if main_result is not None:
                                    st.success("📊 Analysis Results:")
                                    st.dataframe(main_result, use_container_width=True)
                                    results_displayed = True
                                    
                                    # Add interpretation for the main result
                                    if not main_result.empty:
                                        try:
                                            with st.spinner("🤖 Generating insights from results..."):
                                                interpretation_prompt = get_interpretation(main_result)
                                                interpretation_response = model.generate_content(interpretation_prompt)
                                                st.success("🧠 AI Interpretation:")
                                                st.write(interpretation_response.text)
                                        except Exception as interp_error:
                                            st.warning(f"Could not generate interpretation: {str(interp_error)}")
                            
                            # 9. Display the main visualization
                            if figures_found:
                                # Prioritize 'fig' if it exists, otherwise use the first figure
                                main_figure = None
                                main_figure_name = None
                                
                                # First, look for 'fig'
                                for var_name, fig_result in figures_found:
                                    if var_name == 'fig':
                                        main_figure = fig_result
                                        main_figure_name = var_name
                                        break
                                
                                # If no 'fig' found, use the first figure
                                if main_figure is None and figures_found:
                                    main_figure = figures_found[0][1]
                                    main_figure_name = figures_found[0][0]
                                
                                # Display the main figure
                                if main_figure is not None:
                                    st.success("📈 Generated Visualization:")
                                    try:
                                        st.pyplot(main_figure, clear_figure=True)
                                        results_displayed = True
                                    except Exception as fig_error:
                                        st.warning(f"Could not display visualization: {str(fig_error)}")
                                
                                # Clear matplotlib figures after displaying
                                plt.close('all')
                            
                            if not results_displayed:
                                st.info("✅ Code executed successfully! Results may have been printed to console or saved to variables not displayed here.")
                                
                        except Exception as code_error:
                            st.error(f"❌ Error executing generated code: {str(code_error)}")
                            st.info("💡 The AI-generated code had an execution error. You can still review the code above and modify it if needed.")
                            
                    else:
                        st.warning("Please upload data first to get AI-powered analysis.")
                        
            except Exception as api_error:
                st.error(f"❌ Error calling Gemini API: {str(api_error)}")
                st.info("💡 Please check your API key and internet connection.")
        else:
            st.warning("⚠️ AI is not configured. Please check your API key configuration.")
            st.write(f"**Your question:** {user_question}")
            if hasattr(st.session_state, 'data_loaded') and st.session_state.data_loaded:
                st.write("**Dataset Info:**")
                st.write(f"- Total rows: {len(st.session_state.df)}")
                st.write(f"- Total columns: {len(st.session_state.df.columns)}")
                st.write(f"- Columns: {', '.join(st.session_state.df.columns.tolist())}")
    else:
        st.warning("Please enter a question first!")

st.markdown("---")

# Main content area
if uploaded_file is not None:
    try:
        # Load data with encoding handling
        encoding_used = "utf-8"  # Default
        
        if uploaded_file.name.endswith('.csv'):
            try:
                # Try UTF-8 first
                df = pd.read_csv(uploaded_file, encoding='utf-8')
                encoding_used = "utf-8"
            except UnicodeDecodeError:
                try:
                    # Reset file pointer and try Latin-1
                    uploaded_file.seek(0)
                    df = pd.read_csv(uploaded_file, encoding='latin-1')
                    encoding_used = "latin-1"
                except UnicodeDecodeError:
                    try:
                        # Reset file pointer and try Windows-1252
                        uploaded_file.seek(0)
                        df = pd.read_csv(uploaded_file, encoding='windows-1252')
                        encoding_used = "windows-1252"
                    except UnicodeDecodeError:
                        # Reset file pointer and try with error handling
                        uploaded_file.seek(0)
                        df = pd.read_csv(uploaded_file, encoding='utf-8', errors='replace')
                        encoding_used = "utf-8 (with error replacement)"
        else:
            df = pd.read_excel(uploaded_file)
            encoding_used = "Excel format"
        
        st.success(f"✅ Successfully loaded {len(df)} rows and {len(df.columns)} columns (encoding: {encoding_used})")
        
        # Store dataframe in session state for global access
        st.session_state.df = df
        st.session_state.data_loaded = True
        
        # Create tabs for different analyses
        tab1, tab2, tab3, tab4 = st.tabs(["📋 Data Overview", "📈 Visualizations", "🔍 Analysis", "🤖 AI Insights"])
        
        with tab1:
            st.subheader("Data Overview")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Rows", len(df))
            with col2:
                st.metric("Total Columns", len(df.columns))
            with col3:
                st.metric("Numeric Columns", len(df.select_dtypes(include=[np.number]).columns))
            with col4:
                st.metric("Missing Values", df.isnull().sum().sum())
            
            st.subheader("Data Preview")
            st.dataframe(df.head(10), use_container_width=True)
            
            st.subheader("Data Types & Statistics")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Data Types:**")
                st.dataframe(df.dtypes.to_frame(name="Data Type"))
            
            with col2:
                st.write("**Basic Statistics:**")
                st.dataframe(df.describe())
        
        with tab2:
            st.subheader("Data Visualizations")
            
            numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            categorical_columns = df.select_dtypes(include=['object']).columns.tolist()
            
            if numeric_columns:
                col1, col2 = st.columns(2)
                
                with col1:
                    selected_column = st.selectbox("Select column for histogram", numeric_columns)
                    if selected_column:
                        fig, ax = plt.subplots()
                        ax.hist(df[selected_column].dropna(), bins=30, alpha=0.7)
                        ax.set_title(f'Distribution of {selected_column}')
                        ax.set_xlabel(selected_column)
                        ax.set_ylabel('Frequency')
                        st.pyplot(fig)
                
                with col2:
                    if len(numeric_columns) >= 2:
                        x_col = st.selectbox("Select X-axis", numeric_columns, key="x_axis")
                        y_col = st.selectbox("Select Y-axis", numeric_columns, key="y_axis")
                        
                        if x_col and y_col:
                            fig = px.scatter(df, x=x_col, y=y_col, title=f'{y_col} vs {x_col}')
                            st.plotly_chart(fig, use_container_width=True)
                
                # Correlation heatmap
                if len(numeric_columns) > 1:
                    st.subheader("Correlation Heatmap")
                    corr_matrix = df[numeric_columns].corr()
                    fig, ax = plt.subplots(figsize=(10, 8))
                    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=ax)
                    st.pyplot(fig)
        
        with tab3:
            st.subheader("Statistical Analysis")
            
            if numeric_columns:
                selected_col = st.selectbox("Select column for analysis", numeric_columns)
                if selected_col:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Mean", f"{df[selected_col].mean():.2f}")
                        st.metric("Median", f"{df[selected_col].median():.2f}")
                    
                    with col2:
                        st.metric("Std Dev", f"{df[selected_col].std():.2f}")
                        st.metric("Min", f"{df[selected_col].min():.2f}")
                    
                    with col3:
                        st.metric("Max", f"{df[selected_col].max():.2f}")
                        st.metric("Missing", df[selected_col].isnull().sum())
            
            # Missing values analysis
            st.subheader("Missing Values Analysis")
            missing_data = df.isnull().sum()
            missing_data = missing_data[missing_data > 0].sort_values(ascending=False)
            
            if len(missing_data) > 0:
                fig, ax = plt.subplots()
                missing_data.plot(kind='bar', ax=ax)
                ax.set_title('Missing Values by Column')
                ax.set_ylabel('Count')
                plt.xticks(rotation=45)
                st.pyplot(fig)
            else:
                st.success("No missing values found in the dataset!")
        
        with tab4:
            st.subheader("AI-Powered Insights")
            
            if st.session_state.ai_configured:
                if st.button("Generate AI Insights"):
                    with st.spinner("🤖 Analyzing data with AI..."):
                        try:
                            # Use the create_prompt function for comprehensive analysis
                            analysis_question = """Provide a comprehensive business intelligence analysis of this dataset. Include:
                            1. Key statistical insights and patterns (store main results in result_df)
                            2. Create 3-4 visualizations showing important trends and patterns (store as fig, fig2, fig3, etc.)
                            3. Data quality assessment
                            4. Business recommendations based on the analysis
                            Generate Python code that creates both data analysis results AND visualizations."""
                            
                            prompt = create_prompt(df, analysis_question)
                            response = model.generate_content(prompt)
                            
                            # Clean response text to remove markdown backticks
                            code_text = response.text
                            if code_text.startswith("```python"):
                                code_text = code_text[9:]
                            if code_text.startswith("```"):
                                code_text = code_text[3:]
                            if code_text.endswith("```"):
                                code_text = code_text[:-3]
                            code_text = code_text.strip()
                            
                            st.success("🤖 AI Analysis Code:")
                            st.code(code_text, language="python")
                            
                            # Execute the analysis code
                            try:
                                local_vars = {
                                    'df': df.copy(),
                                    'pd': pd,
                                    'np': np,
                                    'plt': plt,
                                    'sns': sns,
                                    'px': px,
                                    'go': go,
                                    're': re,  # Add regex module for text processing
                                    'datetime': datetime,  # Add datetime for date operations
                                    'math': math  # Add math for mathematical operations
                                }
                                
                                # Clear any existing matplotlib figures
                                plt.close('all')
                                
                                exec(code_text, globals(), local_vars)
                                
                                # Collect all results
                                results_displayed = False
                                dataframes_found = []
                                figures_found = []
                                
                                for var_name, var_value in local_vars.items():
                                    if isinstance(var_value, pd.DataFrame) and var_name not in ['df']:
                                        dataframes_found.append((var_name, var_value))
                                    elif hasattr(var_value, 'savefig'):
                                        figures_found.append((var_name, var_value))
                                
                                # Also check for current matplotlib figures that might not be stored in variables
                                current_figs = plt.get_fignums()
                                if current_figs and not figures_found:
                                    for fig_num in current_figs:
                                        fig = plt.figure(fig_num)
                                        figures_found.append((f"figure_{fig_num}", fig))
                                
                                # Display the most relevant result dataframe
                                if dataframes_found:
                                    # Prioritize non-result_df dataframes, then result_df
                                    main_result = None
                                    main_result_name = None
                                    
                                    # First, look for non-result_df dataframes
                                    for var_name, df_result in dataframes_found:
                                        if var_name != 'result_df':
                                            main_result = df_result
                                            main_result_name = var_name
                                            break
                                    
                                    # If no non-result_df found, use result_df
                                    if main_result is None:
                                        for var_name, df_result in dataframes_found:
                                            if var_name == 'result_df':
                                                main_result = df_result
                                                main_result_name = var_name
                                                break
                                    
                                    # Display the main result
                                    if main_result is not None:
                                        st.success("📊 Analysis Results:")
                                        st.dataframe(main_result, use_container_width=True)
                                        results_displayed = True
                                        
                                        # Add interpretation for the main result
                                        if not main_result.empty:
                                            try:
                                                with st.spinner("🤖 Generating business insights..."):
                                                    interpretation_prompt = get_interpretation(main_result)
                                                    interpretation_response = model.generate_content(interpretation_prompt)
                                                    st.success("🧠 Business Intelligence Summary:")
                                                    st.write(interpretation_response.text)
                                            except Exception as interp_error:
                                                st.warning(f"Could not generate interpretation: {str(interp_error)}")
                                
                                # Display the main visualization
                                if figures_found:
                                    # Prioritize 'fig' if it exists, otherwise use the first figure
                                    main_figure = None
                                    main_figure_name = None
                                    
                                    # First, look for 'fig'
                                    for var_name, fig_result in figures_found:
                                        if var_name == 'fig':
                                            main_figure = fig_result
                                            main_figure_name = var_name
                                            break
                                    
                                    # If no 'fig' found, use the first figure
                                    if main_figure is None and figures_found:
                                        main_figure = figures_found[0][1]
                                        main_figure_name = figures_found[0][0]
                                    
                                    # Display the main figure
                                    if main_figure is not None:
                                        st.success("📈 Analysis Visualization:")
                                        try:
                                            st.pyplot(main_figure, clear_figure=True)
                                            results_displayed = True
                                        except Exception as fig_error:
                                            st.warning(f"Could not display visualization: {str(fig_error)}")
                                    
                                    # Clear matplotlib figures after displaying
                                    plt.close('all')
                                
                                if not results_displayed:
                                    st.info("✅ Analysis completed! Results may have been processed internally.")
                                    
                            except Exception as exec_error:
                                st.error(f"❌ Error executing analysis code: {str(exec_error)}")
                                st.info("💡 You can still review the generated code above.")
                            
                        except Exception as e:
                            st.error(f"Error generating AI insights: {str(e)}")
                            # Fallback to basic insights
                            st.subheader("Basic Dataset Insights:")
                            st.write(f"• Dataset contains {len(df)} records with {len(df.columns)} features")
                            if numeric_columns:
                                st.write(f"• Key numeric columns: {', '.join(numeric_columns[:3])}")
                            if categorical_columns:
                                st.write(f"• Categorical features: {', '.join(categorical_columns[:3])}")
            else:
                st.warning("⚠️ AI insights require Gemini API configuration.")
                st.info("Add your GEMINI_API_KEY to Streamlit secrets to enable AI-powered insights.")
                
                # Show basic insights without AI
                st.subheader("Basic Dataset Insights:")
                st.write(f"• Dataset contains {len(df)} records with {len(df.columns)} features")
                if numeric_columns:
                    st.write(f"• Key numeric columns: {', '.join(numeric_columns[:3])}")
                if categorical_columns:
                    st.write(f"• Categorical features: {', '.join(categorical_columns[:3])}")
    
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")

else:
    st.info("👆 Please upload a CSV or Excel file to get started")
    
    # Sample data section
    st.subheader("📊 Sample Data Available")
    if st.button("Load Sample Sales Data"):
        # Create sample data
        sample_data = {
            'Date': pd.date_range('2024-01-01', periods=100, freq='D'),
            'Product': np.random.choice(['Product A', 'Product B', 'Product C', 'Product D'], 100),
            'Sales': np.random.randint(100, 1000, 100),
            'Revenue': np.random.uniform(1000, 10000, 100),
            'Region': np.random.choice(['North', 'South', 'East', 'West'], 100)
        }
        df = pd.DataFrame(sample_data)
        
        # Store in session state for global access
        st.session_state.df = df
        st.session_state.data_loaded = True
        
        st.success("Sample data loaded!")
        st.dataframe(df.head(), use_container_width=True)
        
        # Quick visualization
        fig = px.line(df, x='Date', y='Sales', color='Product', 
                     title='Sample Sales Data Over Time')
        st.plotly_chart(fig, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("Built with ❤️ using Streamlit, Pandas, and Google AI") 