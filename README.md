# YouTube Stalker (yt_stlk)

A Flask web application that allows users to analyze YouTube user activity, including videos, shorts, and playlist additions.

## Features
- YouTube user activity tracking and stalking
- Public playlist analysis with last added items
- Recent uploads with thumbnails and descriptions  
- Public activity monitoring (uploads, playlist additions)
- Channel statistics (subscribers, views, video count)
- User-friendly web interface with responsive design
- Real-time YouTube API data fetching

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up YouTube API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the YouTube Data API v3:
   - Navigate to "APIs & Services" > "Library"
   - Search for "YouTube Data API v3"
   - Click "Enable"
4. Create API credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy your API key

### 3. Configure Environment Variables
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env file and add your YouTube API key
# Replace 'your_youtube_api_key_here' with your actual API key
```

### 4. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Usage
1. Open your browser and go to `http://localhost:5000`
2. Enter a YouTube username in the search box
3. Click "Stalk User" to see detailed analytics
4. View channel statistics, recent uploads, and video information

## API Requirements
- YouTube Data API v3 access
- Google Cloud Platform project with YouTube API enabled
- Valid API key with YouTube Data API v3 enabled

## Error Handling
The application includes comprehensive error handling for:
- Missing API key configuration
- Invalid YouTube usernames
- YouTube API rate limits and errors
- Network connectivity issues

## File Structure
```
yt_stlk/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── templates/
│   ├── index.html        # Home page with search form
│   └── results.html      # Results display page
└── static/
    └── css/
        └── style.css     # Styling for the application
```

## Troubleshooting
- Ensure your YouTube API key is valid and has YouTube Data API v3 enabled
- Check that the .env file exists in the project root with your API key
- Verify all dependencies are installed correctly
- Check console for any error messages

## License
This project is for educational purposes. Please ensure you comply with YouTube's Terms of Service when using this application.
