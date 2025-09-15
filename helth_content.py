

import streamlit as st
import requests
from datetime import datetime, timedelta

# YouTube API Key
API_KEY = "AIzaSyCs1iyW_LQ3LAbclYXt91JmfHBT8HM1vTI"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Trending Channel Finder")

# Input for keyword
keyword = st.text_input("Seniors ke Liye Health Nuskha", "60+ उम्र के पुरुषों की ताकत बढ़ाने के उपाय", "Superfood aur Health Tips Seniors ke Liye", "वरिष्ठ पुरुषों की ताकत बढ़ाने की दवा",
"60 ke baad ka khaana", "बुजुर्गों_की_ताकत", "Seniors ki Kamzori Door Karne ke Upay", "swasthya ke liye superfoods", "Superfood aur Health Tips:", "")

# Fixed to 15 days
DAYS = 15

# Search Button
if st.button("Search Channels"):
    if not keyword.strip():
        st.error("Please enter a keyword to search!")
    else:
        try:
            # Calculate publishedAfter date
            start_date = (datetime.utcnow() - timedelta(days=DAYS)).isoformat("T") + "Z"
            st.info(f"Searching for videos from last {DAYS} days with keyword '{keyword}'...")

            # Search videos
            search_params = {
                "part": "snippet",
                "q": keyword,
                "type": "video",
                "order": "viewCount",
                "publishedAfter": start_date,
                "maxResults": 20,
                "key": API_KEY,
            }
            search_response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
            search_data = search_response.json()

            if "items" not in search_data or not search_data["items"]:
                st.warning("No videos found for this keyword.")
            else:
                videos = search_data["items"]
                video_ids = [video["id"]["videoId"] for video in videos]
                channel_ids = [video["snippet"]["channelId"] for video in videos]

                # Get video statistics
                stats_params = {
                    "part": "statistics",
                    "id": ",".join(video_ids),
                    "key": API_KEY,
                }
                stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
                stats_data = stats_response.json()

                if "items" not in stats_data or not stats_data["items"]:
                    st.warning("Video statistics not found.")
                else:
                    # Get channel statistics
                    unique_channel_ids = list(set(channel_ids))
                    channel_params = {
                        "part": "statistics",
                        "id": ",".join(unique_channel_ids),
                        "key": API_KEY,
                    }
                    channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
                    channel_data = channel_response.json()

                    if "items" not in channel_data or not channel_data["items"]:
                        st.warning("Channel statistics not found.")
                    else:
                        channels_dict = {}
                        for channel in channel_data["items"]:
                            channels_dict[channel["id"]] = int(channel["statistics"].get("subscriberCount", 0))

                        result_count = 0
                        for video, stat in zip(videos, stats_data["items"]):
                            video_id = video["id"]["videoId"]
                            title = video["snippet"]["title"]
                            description = video["snippet"]["description"][:200]
                            video_url = f"https://www.youtube.com/watch?v={video_id}"
                            views = int(stat["statistics"].get("viewCount", 0))
                            channel_id = video["snippet"]["channelId"]
                            subs = channels_dict.get(channel_id, 0)

                            # Apply your filters
                            if 5000 <= views <= 20000 and 800 <= subs <= 1200:
                                result_count += 1
                                st.markdown(f"### {title}")
                                st.markdown(f"**Views:** {views}")
                                st.markdown(f"**Subscribers:** {subs}")
                                st.markdown(f"**Description:** {description}")
                                st.markdown(f"[Watch Video]({video_url})")
                                st.write("---")

                        if result_count == 0:
                            st.warning("No channels found matching the criteria.")
                        else:
                            st.success(f"Found {result_count} channels matching your criteria!")

        except Exception as e:
            st.error(f"An error occurred: {e}")
