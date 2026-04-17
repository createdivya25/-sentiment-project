# Social Media Sentiment Aggregator

A production-ready **ETL-style sentiment analysis pipeline** for processing noisy social media posts, tweets, and user-generated content. Built with Flask, featuring text normalization, lexicon-based sentiment scoring, and structured output for BI/ML workflows.

## 🎯 Features

- **Multi-format ingestion**: Upload JSON or CSV files containing tweets/posts
- **Text normalization**: Removes emojis, hashtags, URLs, stopwords, and special characters
- **Sentiment scoring**: Lexicon-based scoring with positive/negative word dictionaries and negation handling
- **Structured output**: Post ID, timestamp, original text, cleaned text, sentiment score, and label
- **Summary metrics**: Aggregate sentiment distribution (positive/neutral/negative counts)
- **Export results**: Download processed data as JSON or CSV
- **Modern UI**: Dark-mode dashboard with real-time processing
- **No external dependencies**: Uses only Flask; sentiment scoring is pure Python

## 🚀 Quick Start

### Installation

```bash
# Clone or download the project
cd sentiment-project

# Create virtual environment (optional but recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the App

```bash
python app.py
```

The server starts on **http://127.0.0.1:5000**

Open the URL in your browser and:
1. Upload a JSON or CSV file with social posts
2. View processed sentiments and summary metrics
3. Download results as JSON or CSV

## 📋 Input Format

### JSON

**Array format:**
```json
[
  {
    "post_id": 1,
    "timestamp": "2026-04-17T09:15:00Z",
    "text": "I love this product! #amazing"
  },
  {
    "post_id": 2,
    "timestamp": "2026-04-17T09:20:00Z",
    "text": "Worst experience ever 😞"
  }
]
```

**Nested JSON (auto-detected):**
```json
{
  "posts": [
    { "post_id": 1, "text": "Great!" },
    { "post_id": 2, "text": "Terrible..." }
  ]
}
```

**Newline-delimited JSON:**
```json
{"post_id": 1, "text": "Love it"}
{"post_id": 2, "text": "Hate it"}
```

### CSV

```csv
post_id,timestamp,text
1,2026-04-17T09:15:00Z,I love this product!
2,2026-04-17T09:20:00Z,Worst service ever...
```

### Field Detection

The app automatically detects these field names (case-insensitive):

| Field | Alternatives |
|-------|--------------|
| **text** | `post`, `message`, `content`, `tweet`, `body` |
| **post_id** | `id`, `tweet_id` |
| **timestamp** | `created_at`, `date`, `time` |

## 📊 Output Format

### Summary Metrics
```
Total Posts: 5
Positive: 3
Neutral: 1
Negative: 1
```

### Processed Results (per-record)

| Field | Description | Example |
|-------|-------------|---------|
| `post_id` | Original post identifier | `1` |
| `timestamp` | Post creation time | `2026-04-17T09:15:00Z` |
| `original_text` | Raw input text | `I love this product! #amazing 😊` |
| `cleaned_text` | Normalized text | `love product amazing` |
| `sentiment_score` | Numeric score (-∞ to +∞) | `3` |
| `sentiment_label` | Category | `Positive`, `Neutral`, or `Negative` |

### Export Options

**JSON Export:**
```json
{
  "summary": {
    "total_posts": 5,
    "positive": 3,
    "neutral": 1,
    "negative": 1
  },
  "results": [
    {
      "post_id": "1",
      "timestamp": "2026-04-17T09:15:00Z",
      "original_text": "I love this product!",
      "cleaned_text": "love product",
      "sentiment_score": 2,
      "sentiment_label": "Positive"
    }
  ]
}
```

**CSV Export** (opens in Excel/Google Sheets):
```
post_id,timestamp,original_text,cleaned_text,sentiment_score,sentiment_label
1,2026-04-17T09:15:00Z,I love this product!,love product,2,Positive
```

## 🧠 Sentiment Scoring

### Algorithm

1. **Text normalization**: Lowercase, remove URLs/mentions, emoji, hashtags, stopwords
2. **Tokenization**: Split into words
3. **Lexicon matching**: Score each token using predefined dictionaries
4. **Negation handling**: Flip sentiment for words preceded by "not", "no", "never"
5. **Classification**:
   - Score > 0 → **Positive**
   - Score < 0 → **Negative**
   - Score = 0 → **Neutral**

### Sentiment Dictionaries

**Positive words** (sample): `amazing` (2), `awesome` (2), `great` (2), `love` (2), `good` (1), `nice` (1), etc.

**Negative words** (sample): `terrible` (2), `worst` (2), `hate` (2), `bad` (1), `slow` (1), `fail` (2), etc.

### Examples

| Text | Score | Label | Notes |
|------|-------|-------|-------|
| "I love this product" | +3 | Positive | Two +1 words |
| "Worst service ever" | -4 | Negative | `worst` (-2) + `service` context |
| "Not bad" | +1 | Positive | Negation flips "bad" to positive |
| "It's okay" | 0 | Neutral | No strong sentiment words |
| "Great but slow" | +1 | Positive | +2 (great) - 1 (slow) = +1 |

## 🎨 UI Walkthrough

### 1. Homepage
- Project description
- File upload form (accepts .json or .csv)
- Expected field hints
- Sample data link

### 2. Processing Results (after upload)
- **Summary metrics**: 4-card display (Total, Positive, Neutral, Negative)
- **Export buttons**: Download JSON or CSV
- **Results table**: Full row-level details (6 columns)

### 3. Export Downloads
- Click **Export JSON** → Downloads `sentiment_results.json`
- Click **Export CSV** → Downloads `sentiment_results.csv`

## 🔧 Customization

### Add Custom Sentiment Words

Edit `POSITIVE_WORDS` and `NEGATIVE_WORDS` dictionaries in `app.py`:

```python
POSITIVE_WORDS = {
    "amazing": 2,
    "awesome": 2,
    "your_word": 1,  # Add your own
}

NEGATIVE_WORDS = {
    "terrible": 2,
    "your_word": -1,  # Add your own
}
```

### Adjust Stopwords

Edit `STOP_WORDS` set in `app.py`:

```python
STOP_WORDS = {
    "a", "an", "and",
    "your_custom_word",  # Add words to ignore
}
```

### Change Port

```bash
PORT=8000 python app.py
```

Or modify the last line:
```python
app.run(debug=True, host="0.0.0.0", port=9000)
```

## 📂 Project Structure

```
sentiment-project/
├── app.py                 # Main Flask app (sentimen analysis, UI, API)
├── requirements.txt       # Python dependencies
├── sample_posts.json      # Example input data
├── README.md              # This file
└── .venv/                 # Virtual environment (auto-created)
```

## 🛠️ Use Cases

### Brand Monitoring
- Upload customer feedback CSV → Identify sentiment trends
- Export results → Feed into Tableau/Power BI dashboards

### ML Feature Generation
- Process Tweet JSON → Generate sentiment scores
- Export CSV → Use as training data for text classifiers

### Real-time Analytics
- Monitor product reviews → Track positive/negative ratio
- Alert on sudden negative spikes

### Content Moderation
- Score user-generated posts → Flag extremely negative content
- Audit sentiment distribution across topics

## 🚀 Deployment

### Docker
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py .
CMD ["python", "app.py"]
```

### AWS Lambda (with API Gateway)
- Package as serverless function
- Trigger from S3 events
- Stream results to DynamoDB

### Heroku
```bash
heroku create your-app-name
git push heroku main
```

## 📋 Dependencies

- **Flask** ≥3.0.0 – Web framework

That's it! No NLP libraries, no ML frameworks—pure Python sentiment scoring.

## ⚠️ Limitations

- **Lexicon-based only**: Simple word matching; doesn't understand context or sarcasm
- **English only**: Designed for English text (can be extended)
- **No model training**: Fixed dictionaries; for production ML, consider transformers (BERT, etc.)

## 🌟 Next Steps

- Add support for detected languages
- Integrate with AWS Glue/Athena for larger datasets
- Add Elasticsearch for full-text search on results
- Build REST API for real-time scoring
- Create admin dashboard for dictionary management

## 📝 License

Open source. Use freely for personal, educational, or commercial projects.

## 👤 Author

Built during Codingera Cloud Application Developer Internship (April-June 2025)

---

**Questions?** Review the sample data at `sample_posts.json` or upload your own CSV/JSON to test!
