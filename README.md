# Markdown to Google Doc Converter

A complete solution for converting markdown meeting notes into fully formatted Google Docs using the Google Docs API. This project is designed to run seamlessly in Google Colab.

## Features

- ✅ Converts markdown headings (H1, H2, H3) to Google Docs heading styles
- ✅ Preserves bullet points and nested lists
- ✅ Converts markdown checkboxes (`- [ ]`) to interactive checkboxes
- ✅ Highlights @mentions with bold and blue text formatting
- ✅ Special formatting for footer sections
- ✅ Batch update requests for efficient document creation
- ✅ Comprehensive error handling
- ✅ Works in Google Colab environment

## Project Structure

```
markdown-to-google-doc/
├── README.md              # This file
├── colab_notebook.ipynb   # Main Jupyter notebook for Google Colab
├── meeting_notes.md       # Sample markdown meeting notes
└── main.py                # Standalone Python script (backup)
```

## Setup Instructions

### 1. Enable Google Docs and Drive APIs

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the following APIs:
   - **Google Docs API**
   - **Google Drive API**
4. Create credentials:
   - Go to "Credentials" → "Create Credentials" → "OAuth client ID"
   - Choose "Desktop app" as the application type
   - Download the credentials JSON file
   - Rename it to `credentials.json`

### 2. Upload credentials.json to Google Colab

1. Open your notebook in Google Colab
2. Click on the folder icon in the left sidebar
3. Click the upload button and select your `credentials.json` file
4. The file will be uploaded to `/content/` directory

### 3. Upload meeting_notes.md

1. Similarly, upload your `meeting_notes.md` file to the Colab environment
2. Or create it directly in the notebook

## How to Run

### Option 1: Google Colab (Recommended)

1. Open `colab_notebook.ipynb` in Google Colab
2. Run all cells sequentially:
   - The first cell installs required dependencies
   - The second cell handles authentication
   - The third cell loads and parses the markdown
   - The fourth cell creates the Google Doc
3. Follow the authentication flow when prompted
4. Your formatted Google Doc will be created in your Google Drive

### Option 2: Local Python Script

1. Install dependencies:
   ```bash
   pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
   ```

2. Place `credentials.json` in the project directory

3. Run the script:
   ```bash
   python main.py
   ```

## How It Works

1. **Authentication**: Uses OAuth 2.0 to authenticate with Google APIs
2. **Markdown Parsing**: Manually parses markdown syntax line by line
3. **Document Creation**: Creates a new Google Doc via the API
4. **Formatting**: Builds batch update requests with:
   - Heading styles for H1, H2, H3
   - Bullet points and nested lists
   - Checkboxes for action items
   - Text formatting for @mentions (bold + blue)
   - Special footer formatting

## Requirements

- Python 3.7+
- Google API Python Client
- Google Auth libraries
- Valid Google Cloud credentials

## Error Handling

The solution includes comprehensive error handling for:
- Missing credentials file
- Authentication failures
- API rate limits
- Invalid markdown syntax
- Network connectivity issues

## Notes

- First-time authentication will open a browser window for OAuth consent
- The generated Google Doc will appear in your Google Drive root folder
- You can modify the document name in the code

---

**Created by:** Srikar Saikondepudi

