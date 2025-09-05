from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv
import googleapiclient.discovery
import googleapiclient.errors
from datetime import datetime, timezone
import humanize

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Add Jinja2 filter for relative time with seconds
@app.template_filter('relative_time')
def relative_time_filter(timestamp):
    """Convert ISO timestamp to relative time with seconds precision"""
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        now = datetime.now(timezone.utc)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        
        # Get precise time difference
        diff = now - dt
        days = diff.days
        hours, remainder = divmod(diff.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        # Return precise relative time
        if days > 0:
            return f"{days} day{'s' if days != 1 else ''}, {hours}h {minutes}m {seconds}s ago"
        elif hours > 0:
            return f"{hours}h {minutes}m {seconds}s ago"
        elif minutes > 0:
            return f"{minutes}m {seconds}s ago"
        else:
            return f"{seconds}s ago"
            
    except (ValueError, TypeError):
        return timestamp

# YouTube API configuration
YOUTUBE_API_SERVICE_NAME = "youtube"
YOUTUBE_API_VERSION = "v3"
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')

def get_youtube_client():
    """Create and return YouTube API client"""
    return googleapiclient.discovery.build(
        YOUTUBE_API_SERVICE_NAME,
        YOUTUBE_API_VERSION,
        developerKey=YOUTUBE_API_KEY
    )

@app.route('/')
def index():
    """Home page with search form"""
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    """Handle user search and return YouTube data"""
    username = request.form.get('username')
    
    if not username:
        return render_template('index.html', error="Please enter a YouTube username")
    
    if not YOUTUBE_API_KEY:
        return render_template('index.html', error="YouTube API key not configured")
    
    try:
        youtube = get_youtube_client()
        
        # Search for channel by username
        search_response = youtube.search().list(
            q=username,
            part="snippet",
            type="channel",
            maxResults=1
        ).execute()
        
        if not search_response.get('items'):
            return render_template('index.html', error=f"No channel found for username: {username}")
        
        channel_id = search_response['items'][0]['snippet']['channelId']
        channel_title = search_response['items'][0]['snippet']['title']
        
        # Get channel details
        channel_response = youtube.channels().list(
            part="snippet,contentDetails,statistics",
            id=channel_id
        ).execute()
        
        channel_data = channel_response['items'][0]
        
        # Get uploads playlist ID
        uploads_playlist_id = channel_data['contentDetails']['relatedPlaylists']['uploads']
        
        # Get videos from uploads playlist
        playlist_items_response = youtube.playlistItems().list(
            part="snippet,contentDetails",
            playlistId=uploads_playlist_id,
            maxResults=20
        ).execute()
        
        videos = []
        for item in playlist_items_response.get('items', []):
            video_data = {
                'title': item['snippet']['title'],
                'description': item['snippet']['description'],
                'published_at': item['snippet']['publishedAt'],
                'video_id': item['contentDetails']['videoId'],
                'thumbnail': item['snippet']['thumbnails']['default']['url'],
                'url': f"https://www.youtube.com/watch?v={item['contentDetails']['videoId']}"
            }
            videos.append(video_data)
        
        # Get public playlists
        playlists_response = youtube.playlists().list(
            part="snippet,contentDetails",
            channelId=channel_id,
            maxResults=50
        ).execute()
        
        playlists = []
        for playlist in playlists_response.get('items', []):
            # Get the last item added to this playlist
            playlist_items = youtube.playlistItems().list(
                part="snippet",
                playlistId=playlist['id'],
                maxResults=1
            ).execute()
            
            last_item = None
            if playlist_items.get('items'):
                last_item = {
                    'title': playlist_items['items'][0]['snippet']['title'],
                    'published_at': playlist_items['items'][0]['snippet']['publishedAt'],
                    'video_id': playlist_items['items'][0]['snippet']['resourceId']['videoId'],
                    'url': f"https://www.youtube.com/watch?v={playlist_items['items'][0]['snippet']['resourceId']['videoId']}"
                }
            
            playlist_data = {
                'id': playlist['id'],
                'title': playlist['snippet']['title'],
                'description': playlist['snippet']['description'],
                'published_at': playlist['snippet']['publishedAt'],
                'item_count': playlist['contentDetails']['itemCount'],
                'last_item': last_item,
                'url': f"https://www.youtube.com/playlist?list={playlist['id']}"
            }
            playlists.append(playlist_data)
        
        # Get channel activities (public activity)
        activities_response = youtube.activities().list(
            part="snippet,contentDetails",
            channelId=channel_id,
            maxResults=20
        ).execute()
        
        activities = []
        for activity in activities_response.get('items', []):
            activity_data = {
                'type': activity['snippet']['type'],
                'published_at': activity['snippet']['publishedAt'],
                'title': activity['snippet']['title'],
                'description': activity['snippet']['description']
            }
            
            # Add specific details based on activity type
            if activity['snippet']['type'] == 'upload':
                activity_data['video_id'] = activity['contentDetails']['upload']['videoId']
                activity_data['url'] = f"https://www.youtube.com/watch?v={activity['contentDetails']['upload']['videoId']}"
            elif activity['snippet']['type'] == 'playlistItem':
                activity_data['playlist_id'] = activity['contentDetails']['playlistItem']['playlistId']
                activity_data['video_id'] = activity['contentDetails']['playlistItem']['resourceId']['videoId']
                activity_data['url'] = f"https://www.youtube.com/watch?v={activity['contentDetails']['playlistItem']['resourceId']['videoId']}"
            
            activities.append(activity_data)
        
        # Get channel statistics
        statistics = channel_data['statistics']
        
        return render_template('results_osint.html', 
                             channel_title=channel_title,
                             channel_id=channel_id,
                             videos=videos,
                             playlists=playlists,
                             activities=activities,
                             statistics=statistics,
                             username=username)
    
    except googleapiclient.errors.HttpError as e:
        error_msg = f"YouTube API error: {e}"
        return render_template('index.html', error=error_msg)
    except Exception as e:
        error_msg = f"An error occurred: {e}"
        return render_template('index.html', error=error_msg)

@app.route('/api/channel/<channel_id>')
def get_channel_info(channel_id):
    """API endpoint to get channel information"""
    try:
        youtube = get_youtube_client()
        
        channel_response = youtube.channels().list(
            part="snippet,contentDetails,statistics",
            id=channel_id
        ).execute()
        
        return jsonify(channel_response['items'][0] if channel_response.get('items') else {})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
