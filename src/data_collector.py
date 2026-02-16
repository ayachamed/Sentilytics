import requests
import json
import time
import pandas as pd
from datetime import datetime, timedelta
import utils

class YouTubeCollector:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://www.googleapis.com/youtube/v3"
        
    def search_videos(self, query, max_results=50, published_after=None, published_before=None):
        """Search videos by keyword with strict constraints"""
        videos = []
        next_page_token = None
        
        # Use the requested max_results directly
        target_results = max_results
        
        print(f"   Targeting {target_results} videos for query '{query}'...")

        url = f"{self.base_url}/search"
        
        while len(videos) < target_results:
            params = {
                'part': 'snippet',
                'q': query,
                'type': 'video',
                'maxResults': min(target_results - len(videos), 50), # API limit = 50
                'key': self.api_key,
                'order': 'relevance'
            }
            
            if published_after:
                params['publishedAfter'] = published_after
            if published_before:
                params['publishedBefore'] = published_before
            if next_page_token:
                params['pageToken'] = next_page_token
                
            try:
                response = requests.get(url, params=params)
                data = response.json()
                
                if 'items' not in data:
                    print(f"   No items found or API error: {data}")
                    break
                    
                for item in data['items']:
                    video_id = item['id']['videoId']
                    
                    
                    stats = self.get_video_details(video_id)
                    
                    if not stats: 
                        continue
                        
                    # Filter Shorts: Duration must be >= 60 seconds
                    duration_str = stats.get('duration', '')
                    duration_seconds = utils.parse_duration(duration_str)
                    if duration_seconds < 60:
                        continue
                        
                    video_data = {
                        'videoId': video_id,
                        'title': item['snippet']['title'],
                        'description': item['snippet']['description'],
                        'publishedAt': item['snippet']['publishedAt'],
                        'channelTitle': item['snippet']['channelTitle'],
                        'query': query,
                        'durationVal': duration_seconds #
                    }
                    video_data.update(stats)
                    videos.append(video_data)
                    
                    if len(videos) >= target_results:
                        break
                
                if 'nextPageToken' in data and len(videos) < target_results:
                    next_page_token = data['nextPageToken']
                    time.sleep(0.2) # API rate limit safety
                else:
                    break
                    
            except Exception as e:
                print(f"Error during search: {e}")
                break
                
        if len(videos) < target_results:
            print(f"   Warning: Could only find {len(videos)} videos matching constraints (Target: {target_results})")

        return videos
    
    def get_video_details(self, video_id):
        """Get video statistics and content details (for duration)"""
        url = f"{self.base_url}/videos"
        params = {
            'part': 'statistics,snippet,contentDetails',
            'id': video_id,
            'key': self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'items' in data and len(data['items']) > 0:
                item = data['items'][0]
                return {
                    'viewCount': item['statistics'].get('viewCount', 0),
                    'likeCount': item['statistics'].get('likeCount', 0),
                    'commentCount': item['statistics'].get('commentCount', 0),
                    'tags': item['snippet'].get('tags', []),
                    'duration': item['contentDetails'].get('duration', ''),
                    'definition': item['contentDetails'].get('definition', '')
                }
        except Exception as e:
            print(f"Error getting video stats {video_id}: {e}")
            
        return None
    
    def get_comments(self, video_id, max_comments=100):
        """Get video comments with English filtering"""
        comments = []
        url = f"{self.base_url}/commentThreads"
        params = {
            'part': 'snippet',
            'videoId': video_id,
            'maxResults': min(max_comments, 100),
            'key': self.api_key,
            'order': 'relevance'
        }
        
        try:
            while len(comments) < max_comments:
                response = requests.get(url, params=params)
                data = response.json()
                
                if 'items' not in data:
                    break
                    
                for item in data['items']:
                    comment_snip = item['snippet']['topLevelComment']['snippet']
                    text = comment_snip['textDisplay']
                    
                    # ENGLISH FILTERING
                    if not utils.is_english(text):
                        continue
                        
                    comments.append({
                        'videoId': video_id,
                        'commentId': item['id'],
                        'author': comment_snip['authorDisplayName'],
                        'text': text,
                        'likeCount': comment_snip['likeCount'],
                        'publishedAt': comment_snip['publishedAt'],
                        'sentiment': 'neutral'
                    })
                
                if 'nextPageToken' in data and len(comments) < max_comments:
                    params['pageToken'] = data['nextPageToken']
                else:
                    break
                    
                time.sleep(0.1)
                
        except Exception as e:
            print(f"Error getting comments {video_id}: {e}")
            
        return comments

    def save_to_files(self, videos_data, output_dir="."):
        """Save data to JSON and CSV files"""
        if not videos_data:
            print("No data to save.")
            return

        # Save videos
        with open(f'{output_dir}/youtube_videos.json', 'w', encoding='utf-8') as f:
            json.dump(videos_data, f, ensure_ascii=False, indent=2)
        
        # Save to CSV
        df_videos = pd.DataFrame(videos_data)
        # Drop complex objects for CSV if needed, but pandas usually handles basic dicts as strings
        df_videos.to_csv(f'{output_dir}/youtube_videos.csv', index=False, encoding='utf-8')
        
        # Save all comments
        all_comments = []
        for video in videos_data:
            all_comments.extend(video.get('comments', []))
        
        with open(f'{output_dir}/youtube_comments.json', 'w', encoding='utf-8') as f:
            json.dump(all_comments, f, ensure_ascii=False, indent=2)
        
        if all_comments:
            df_comments = pd.DataFrame(all_comments)
            df_comments.to_csv(f'{output_dir}/youtube_comments.csv', index=False, encoding='utf-8')

def main():
    # Load configuration
    try:
        import config
        API_KEY = config.API_KEY
    except ImportError:
        print("Error: config.py file is missing. Please create a config.py file with your API_KEY.")
        return
    
    print("=" * 70)
    print(" SENTILYTICS - YouTube Sentiment Analysis Tool")
    print("=" * 70)
    print("\nThis tool will collect YouTube videos and comments based on your search queries.")
    print("You will be asked to provide 5 search keywords/queries and a date range.\n")
    
    # Get user input for search queries
    queries = []
    print("Please enter 5 search queries/keywords for your analysis:")
    for i in range(5):
        while True:
            query = input(f"  Query {i+1}: ").strip()
            if query:
                queries.append(query)
                break
            else:
                print("    Error: Query cannot be empty. Please try again.")
    
    # Get date range from user
    print("\nEnter the date range for video search:")
    print("(Format: YYYY-MM-DD)")
    
    # Calculate defaults (Last 1 year)
    today = datetime.now()
    one_year_ago = today - timedelta(days=365)
    default_end = today.strftime("%Y-%m-%d")
    default_start = one_year_ago.strftime("%Y-%m-%d")
    
    while True:
        start_date = input(f"  Start date [{default_start}]: ").strip()
        if not start_date:
            start_date = default_start
            
        try:
            # Validate date format
            datetime.strptime(start_date, "%Y-%m-%d")
            break
        except ValueError:
            print("    Error: Invalid date format. Please use YYYY-MM-DD")
    
    while True:
        end_date = input(f"  End date [{default_end}]: ").strip()
        if not end_date:
            end_date = default_end
            
        try:
            # Validate date format
            datetime.strptime(end_date, "%Y-%m-%d")
            break
        except ValueError:
            print("    Error: Invalid date format. Please use YYYY-MM-DD")
    
    # Convert to ISO format for API
    published_after = f"{start_date}T00:00:00Z"
    published_before = f"{end_date}T23:59:59Z"
    
    collector = YouTubeCollector(API_KEY)
    all_videos_data = []
    
    print("\n" + "=" * 70)
    print(" Starting YouTube data collection...")
    print("=" * 70)
    print(f" Period: {start_date} to {end_date}")
    print(f" Search Queries: {queries}")
    print(" Constraints: >60s duration (excludes Shorts), English comments only")
    print(" Target: 100 videos per query, 30 comments per video")
    print("=" * 70 + "\n")
    
    for i, query in enumerate(queries, 1):
        print(f"\n[Query {i}/{len(queries)}] Searching for: '{query}'")
        
        # Calculate midpoint for splitting into two periods
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        # Ensure start is before end
        if start_dt > end_dt:
            start_dt, end_dt = end_dt, start_dt
            
        mid_dt = start_dt + (end_dt - start_dt) / 2
        
        # Period 1: Start to midpoint
        p1_start = published_after
        p1_end = mid_dt.strftime("%Y-%m-%dT23:59:59Z")
        
        # Period 2: Midpoint to end
        p2_start = (mid_dt + timedelta(days=1)).strftime("%Y-%m-%dT00:00:00Z")
        p2_end = published_before
        
        print(f"   - Period 1: {start_date} to {mid_dt.strftime('%Y-%m-%d')} (Target: 50)")
        videos_p1 = collector.search_videos(query, max_results=50, published_after=p1_start, published_before=p1_end)
        
        print(f"   - Period 2: {(mid_dt + timedelta(days=1)).strftime('%Y-%m-%d')} to {end_date} (Target: 50)")
        videos_p2 = collector.search_videos(query, max_results=50, published_after=p2_start, published_before=p2_end)
        
        videos = videos_p1 + videos_p2
        
        # Fill up to 100 if underdelivered
        if len(videos) < 100:
            deficit = 100 - len(videos)
            print(f"   - Deficit of {deficit}, trying full range fallback...")
            fallback = collector.search_videos(
                query, 
                max_results=deficit, 
                published_after=published_after, 
                published_before=published_before
            )
            # Avoid duplicates
            existing_ids = {v['videoId'] for v in videos}
            for fb_v in fallback:
                if fb_v['videoId'] not in existing_ids:
                    videos.append(fb_v)
                    if len(videos) >= 100:
                        break
        
        print(f"   - Found {len(videos)} videos for this query")
        
        for j, video in enumerate(videos, 1):
            print(f"   [{j}/{len(videos)}] {video['title'][:60]}... ({video.get('duration', 'N/A')})")
            
            # Get comments
            comments = collector.get_comments(video['videoId'], max_comments=30)
            video['comments'] = comments
            video['commentsCount'] = len(comments)
            
            all_videos_data.append(video)
            
            time.sleep(0.5)
        
        time.sleep(1)
    
    # Save data
    print(f"\n" + "=" * 70)
    print(" Saving data to files...")
    print("=" * 70)
    collector.save_to_files(all_videos_data, output_dir="data")
    
    # Statistics
    total_comments = sum(len(video.get('comments', [])) for video in all_videos_data)
    print(f"\n" + "=" * 70)
    print(" COLLECTION COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    print(f" Statistics:")
    print(f"   - Videos collected: {len(all_videos_data)}")
    print(f"   - Comments collected: {total_comments}")
    print(f"   - Average comments per video: {total_comments/len(all_videos_data) if all_videos_data else 0:.1f}")
    print(f"\n Files created in 'data/' directory:")
    print(f"   - youtube_videos.json")
    print(f"   - youtube_videos.csv")
    print(f"   - youtube_comments.json")
    print(f"   - youtube_comments.csv")
    print(f"\n Next steps:")
    print(f"   1. Run 'python src/data_analyzer.py' to analyze the data")
    print(f"   2. Run 'python src/data_visualizer.py' to generate visualizations")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
