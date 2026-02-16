1. Sentilytics

> **General-purpose YouTube sentiment analysis powered by Big Data technologies**

1. Analyze YouTube videos and comments on any topic using the YouTube Data API, Apache Spark, and Hadoop HDFS. Get insights on engagement, trends, sentiment, and audience behavior.

---

## Features

- 🔍 **Custom Search Queries** - Analyze any topic with your own 5 search terms
- 📊 **Comprehensive Analytics** - Video stats, comment sentiment, temporal trends, keyword analysis
- 🎨 **Rich Visualizations** - Auto-generated charts and graphs
- ⚡ **Big Data Processing** - PySpark for scalable analysis
- 💾 **Distributed Storage** - Optional HDFS integration
- 🌐 **English Filtering** - Automatic language detection for comments

---

## Quick Start

### 1. Prerequisites

```bash
# Required
- Python 3.7+
- YouTube Data API v3 key (free from Google Cloud Console)

# Optional
- Apache Spark (for PySpark analysis)
- Hadoop HDFS (for distributed storage)
```

### 2. Installation

```bash
# Clone or download the project
cd Sentilytics

# Install dependencies
pip install requests pandas matplotlib pyspark
```

### 3. Configure API Key

1. Get your free API key from [Google Cloud Console](https://console.cloud.google.com)
2. Enable YouTube Data API v3
3. Add your key to `src/config.py`:

```python
API_KEY = 'YOUR_API_KEY_HERE'
```

### 4. Run Analysis

```bash
# Step 1: Collect data (interactive prompts)
python src/data_collector.py

# Step 2: Analyze with PySpark
python src/data_analyzer.py

# Step 3: Generate visualizations
python src/data_visualizer.py
```

**That's it!** Check the `outputs/` folder for your charts.

---

## How It Works

### Data Collection

When you run `data_collector.py`, you'll be prompted to enter:

- **5 search queries** (e.g., "machine learning", "python tutorials", "cooking recipes")
- **Date range** (YYYY-MM-DD format). Defaults to the past year if left blank.

The tool then:

- Fetches up to 100 videos per query
- Filters videos >60 seconds (excludes Shorts)
- Collects up to 30 English comments per video
- Saves data as JSON and CSV

### Analysis & Visualization

- **PySpark Analysis**: Statistical insights, top channels, keyword extraction, temporal trends
- **Visualizations**: 6 auto-generated charts including top channels, keyword frequency, timeline evolution, and more

---

## Output Files

```
data/
├── youtube_videos.json       # Video metadata
├── youtube_videos.csv
├── youtube_comments.json     # Comment data
└── youtube_comments.csv

outputs/
├── top_channels.png          # Top 10 channels by video count
├── top_words.png             # Most frequent keywords
├── query_performance.png     # Views/likes by search query
├── top_videos.png            # Most viewed videos
├── timeline.png              # Temporal evolution
├── query_distribution.png    # Search query distribution
├── analysis_videos_pyspark.csv
└── analysis_comments_pyspark.csv
```

---

## Use Cases

| Use Case                      | Example Queries                                                                          |
| ----------------------------- | ---------------------------------------------------------------------------------------- |
| **Brand Monitoring**    | "Nike shoes", "Nike reviews", "Nike ads", "Nike sports", "Nike news"                     |
| **Competitor Analysis** | "iPhone 15", "Samsung Galaxy", "Pixel 8", "OnePlus 12", "Xiaomi 14"                      |
| **Trend Research**      | "AI trends 2024", "machine learning", "ChatGPT", "AI tools", "automation"                |
| **Market Research**     | "electric cars", "Tesla Model 3", "EV reviews", "charging stations", "battery tech"      |
| **Academic Research**   | "climate change", "renewable energy", "sustainability", "carbon footprint", "green tech" |

---

## Optional: HDFS Integration

If you have Hadoop HDFS set up:

```bash
# Create HDFS directory
hdfs dfs -mkdir -p /user/project/youtube_data

# Upload data
hdfs dfs -put data/youtube_videos.json /user/project/youtube_data/
hdfs dfs -put data/youtube_comments.json /user/project/youtube_data/

# Verify
hdfs dfs -ls /user/project/youtube_data/
```

---

## API Limits

YouTube Data API v3 has a daily quota (10,000 units by default). Each video search costs ~100 units, each comment fetch costs ~1 unit.

**Tip**: Start with a narrow date range to stay within limits.

---

## Troubleshooting

| Issue                        | Solution                                                                         |
| ---------------------------- | -------------------------------------------------------------------------------- |
| **API quota exceeded** | Wait 24 hours or create a new API key                                            |
| **Import errors**      | Ensure all packages installed:`pip install requests pandas matplotlib pyspark` |
| **No data collected**  | Check API key is valid, verify internet connection                               |
| **PySpark errors**     | Install PySpark:`pip install pyspark`                                          |

---

## Project Structure

```
Sentilytics/
├── src/
│   ├── config.py              # API key configuration
│   ├── data_collector.py      # YouTube data collection
│   ├── data_analyzer.py       # PySpark analysis
│   ├── data_visualizer.py     # Chart generation
│   └── utils.py               # Helper functions
├── data/                      # Collected data (JSON/CSV)
├── outputs/                   # Generated charts and analysis
└── README.md                  # This file
```

---

## License

For educational and research purposes. Comply with [YouTube API Terms of Service](https://developers.google.com/youtube/terms/api-services-terms-of-service).
