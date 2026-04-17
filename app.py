from __future__ import annotations

import csv
import io
import json
import os
import re
from collections import Counter

from flask import Flask, render_template_string, request, jsonify, send_file

app = Flask(__name__)

STOP_WORDS = {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "but",
        "by",
        "for",
        "from",
        "had",
        "has",
        "have",
        "he",
        "her",
        "him",
        "his",
        "i",
        "in",
        "is",
        "it",
        "its",
        "me",
        "my",
        "of",
        "on",
        "or",
        "our",
        "she",
        "so",
        "that",
        "the",
        "their",
        "them",
        "they",
        "this",
        "to",
        "was",
        "we",
        "were",
        "with",
        "you",
        "your",
}

POSITIVE_WORDS = {
        "amazing": 2,
        "awesome": 2,
        "best": 2,
        "better": 1,
        "excellent": 2,
        "fantastic": 2,
        "good": 1,
        "great": 2,
        "happy": 1,
        "love": 2,
        "loved": 2,
        "nice": 1,
        "positive": 1,
        "success": 2,
        "super": 1,
        "wonderful": 2,
}

NEGATIVE_WORDS = {
        "angry": 1,
        "bad": 1,
        "bug": 1,
        "bugs": 1,
        "delay": 1,
        "disappointed": 2,
        "disappointing": 2,
        "awful": 2,
        "fail": 2,
        "failure": 2,
        "hate": 2,
        "hated": 2,
        "horrible": 2,
        "poor": 1,
        "sad": 1,
        "slow": 1,
        "terrible": 2,
        "waste": 2,
        "worst": 2,
}

NEGATIONS = {"not", "no", "never", "none", "n't"}

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Sentiment Aggregator</title>
    <style>
        :root {
            --bg: #0f172a;
            --panel: rgba(15, 23, 42, 0.78);
            --card: rgba(255, 255, 255, 0.94);
            --text: #0f172a;
            --muted: #64748b;
            --border: rgba(148, 163, 184, 0.25);
            --accent: #f97316;
            --accent-2: #14b8a6;
            --good: #16a34a;
            --bad: #dc2626;
            --neutral: #475569;
            --shadow: 0 24px 80px rgba(15, 23, 42, 0.28);
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            color: #e2e8f0;
            background:
                radial-gradient(circle at top left, rgba(249, 115, 22, 0.24), transparent 26%),
                radial-gradient(circle at top right, rgba(20, 184, 166, 0.2), transparent 24%),
                linear-gradient(135deg, #020617 0%, #0f172a 45%, #111827 100%);
            min-height: 100vh;
        }
        .shell {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px 56px;
        }
        .hero {
            display: grid;
            grid-template-columns: 1.2fr 0.8fr;
            gap: 24px;
            align-items: stretch;
            margin-bottom: 24px;
        }
        .hero-card, .panel, .metric, .table-wrap {
            background: var(--panel);
            border: 1px solid var(--border);
            box-shadow: var(--shadow);
            backdrop-filter: blur(18px);
            border-radius: 24px;
        }
        .hero-card {
            padding: 30px;
            position: relative;
            overflow: hidden;
        }
        .hero-card::after {
            content: "";
            position: absolute;
            inset: auto -40px -60px auto;
            width: 180px;
            height: 180px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(249, 115, 22, 0.28), transparent 70%);
        }
        .eyebrow {
            color: #fbbf24;
            text-transform: uppercase;
            letter-spacing: 0.2em;
            font-size: 12px;
            margin-bottom: 14px;
        }
        h1 {
            margin: 0;
            font-size: clamp(34px, 5vw, 58px);
            line-height: 1.02;
        }
        .hero-card p {
            margin: 16px 0 0;
            max-width: 60ch;
            color: #cbd5e1;
            line-height: 1.6;
        }
        .stack {
            display: grid;
            gap: 16px;
        }
        .panel {
            padding: 24px;
        }
        .panel h2 {
            margin: 0 0 10px;
            font-size: 18px;
        }
        .panel ul {
            margin: 0;
            padding-left: 18px;
            color: #cbd5e1;
            line-height: 1.7;
        }
        .upload-box {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            align-items: center;
            margin-top: 18px;
        }
        input[type="file"] {
            flex: 1;
            min-width: 240px;
            color: #cbd5e1;
            padding: 14px;
            border-radius: 16px;
            border: 1px dashed rgba(148, 163, 184, 0.4);
            background: rgba(15, 23, 42, 0.45);
        }
        button {
            border: 0;
            padding: 14px 20px;
            border-radius: 16px;
            font-weight: 700;
            color: white;
            background: linear-gradient(135deg, var(--accent), #fb7185);
            cursor: pointer;
            box-shadow: 0 18px 35px rgba(249, 115, 22, 0.28);
        }
        .metrics {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 16px;
            margin: 24px 0;
        }
        .metric {
            padding: 18px 20px;
            background: rgba(15, 23, 42, 0.85);
        }
        .metric .label {
            color: #94a3b8;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.12em;
        }
        .metric .value {
            font-size: 28px;
            font-weight: 800;
            margin-top: 8px;
        }
        .metric .value.good { color: #4ade80; }
        .metric .value.bad { color: #f87171; }
        .metric .value.neutral { color: #cbd5e1; }
        .status {
            display: inline-flex;
            align-items: center;
            padding: 8px 12px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: 700;
        }
        .status.positive { background: rgba(22, 163, 74, 0.16); color: #86efac; }
        .status.negative { background: rgba(220, 38, 38, 0.16); color: #fca5a5; }
        .status.neutral { background: rgba(71, 85, 105, 0.32); color: #e2e8f0; }
        .table-wrap {
            padding: 18px;
            overflow: auto;
            background: rgba(15, 23, 42, 0.78);
        }
        table {
            width: 100%;
            border-collapse: collapse;
            color: #e2e8f0;
            min-width: 900px;
        }
        th, td {
            padding: 12px 10px;
            text-align: left;
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
            vertical-align: top;
            font-size: 14px;
        }
        th {
            color: #94a3b8;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.12em;
        }
        .error {
            margin-top: 16px;
            padding: 14px 16px;
            border-radius: 16px;
            background: rgba(220, 38, 38, 0.12);
            color: #fecaca;
            border: 1px solid rgba(248, 113, 113, 0.2);
        }
        .subtle {
            color: #94a3b8;
            font-size: 14px;
        }
        code {
            background: rgba(15, 23, 42, 0.5);
            padding: 2px 6px;
            border-radius: 8px;
            color: #fde68a;
        }
        @media (max-width: 900px) {
            .hero, .metrics { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <main class="shell">
        <section class="hero">
            <div class="hero-card">
                <div class="eyebrow">Social Media Sentiment Aggregator</div>
                <h1>ETL-style sentiment analysis for noisy social posts</h1>
                <p>
                    Upload a JSON or CSV file containing tweets or posts. The app cleans text,
                    removes noise like hashtags and emojis, scores sentiment with a lexicon,
                    and returns structured output ready for BI or ML workflows.
                </p>
                <form class="upload-box" method="POST" enctype="multipart/form-data">
                    <input type="file" name="file" accept=".json,.csv,application/json,text/csv" required>
                    <button type="submit">Process file</button>
                </form>
                <p class="subtle">Expected fields: <code>text</code>, <code>post_id</code>, and optionally <code>timestamp</code>. JSON can be an array of objects or newline-delimited records.</p>
            </div>
            <div class="stack">
                <div class="panel">
                    <h2>Pipeline</h2>
                    <ul>
                        <li>Ingest JSON/CSV from upload, S3-style source, or exported feeds.</li>
                        <li>Normalize text with lowercase, noise removal, and stopword filtering.</li>
                        <li>Score each post using predefined positive and negative dictionaries.</li>
                        <li>Emit structured records with sentiment labels and aggregate metrics.</li>
                    </ul>
                </div>
                <div class="panel">
                    <h2>Use Case</h2>
                    <ul>
                        <li>Trend dashboards for brand monitoring.</li>
                        <li>ML feature generation for downstream classifiers.</li>
                        <li>Quick demo of cloud ETL logic without needing Glue.</li>
                    </ul>
                </div>
            </div>
        </section>

        {% if error %}
            <div class="error">{{ error }}</div>
        {% endif %}

        {% if summary %}
            <section style="margin: 24px 0; display: flex; gap: 12px; flex-wrap: wrap;">
                <button onclick="downloadJSON()" style="flex: 0 0 auto; background: linear-gradient(135deg, #14b8a6, #06b6d4); border: 0; padding: 14px 20px; border-radius: 16px; font-weight: 700; color: white; cursor: pointer; box-shadow: 0 18px 35px rgba(20, 184, 166, 0.28);">📥 Export JSON</button>
                <button onclick="downloadCSV()" style="flex: 0 0 auto; background: linear-gradient(135deg, #6366f1, #8b5cf6); border: 0; padding: 14px 20px; border-radius: 16px; font-weight: 700; color: white; cursor: pointer; box-shadow: 0 18px 35px rgba(99, 102, 241, 0.28);">📊 Export CSV</button>
            </section>

            <script>
                const resultsData = {
                    rows: [
                        {% for row in rows %}
                            {
                                post_id: {{ row.post_id }},
                                timestamp: "{{ row.timestamp }}",
                                text: "{{ row.text|replace('"', '\\"') }}",
                                cleaned_text: "{{ row.cleaned_text|replace('"', '\\"') }}",
                                sentiment_score: {{ row.sentiment_score }},
                                sentiment_label: "{{ row.sentiment_label }}"
                            }{{ "," if not loop.last else "" }}
                        {% endfor %}
                    ],
                    summary: {
                        total_posts: {{ summary.total_posts }},
                        positive: {{ summary.positive }},
                        neutral: {{ summary.neutral }},
                        negative: {{ summary.negative }}
                    }
                };

                function downloadJSON() {
                    fetch('/api/download-json', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(resultsData)
                    })
                    .then(r => r.json())
                    .then(data => {
                        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                        const url = URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = 'sentiment_results.json';
                        a.click();
                    });
                }

                function downloadCSV() {
                    fetch('/api/download-csv', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(resultsData)
                    })
                    .then(r => r.blob())
                    .then(blob => {
                        const url = URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = 'sentiment_results.csv';
                        a.click();
                    });
                }
            </script>

            <section class="metrics">
                <div class="metric">
                    <div class="label">Total Posts</div>
                    <div class="value">{{ summary.total_posts }}</div>
                </div>
                <div class="metric">
                    <div class="label">Positive</div>
                    <div class="value good">{{ summary.positive }}</div>
                </div>
                <div class="metric">
                    <div class="label">Neutral</div>
                    <div class="value neutral">{{ summary.neutral }}</div>
                </div>
                <div class="metric">
                    <div class="label">Negative</div>
                    <div class="value bad">{{ summary.negative }}</div>
                </div>
            </section>

            <section class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>Post ID</th>
                            <th>Timestamp</th>
                            <th>Original Text</th>
                            <th>Cleaned Text</th>
                            <th>Score</th>
                            <th>Label</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for row in rows %}
                            <tr>
                                <td>{{ row.post_id }}</td>
                                <td>{{ row.timestamp }}</td>
                                <td>{{ row.text }}</td>
                                <td>{{ row.cleaned_text }}</td>
                                <td>{{ row.sentiment_score }}</td>
                                <td><span class="status {{ row.sentiment_label|lower }}">{{ row.sentiment_label }}</span></td>
                            </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </section>
        {% endif %}
    </main>
</body>
</html>
"""


def normalize_text(text: str) -> str:
        text = str(text or "").lower()
        text = re.sub(r"http\S+|www\.\S+", " ", text)
        text = re.sub(r"@[\w_]+", " ", text)
        text = re.sub(r"#", "", text)
        text = re.sub(r"[\U00010000-\U0010ffff]", " ", text)
        text = re.sub(r"[^a-z0-9\s']", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return " ".join(word for word in text.split() if word not in STOP_WORDS)


def calculate_sentiment_score(text: str) -> tuple[int, str]:
        tokens = normalize_text(text).split()
        score = 0
        negate_next = False

        for token in tokens:
                if token in NEGATIONS:
                        negate_next = True
                        continue

                token_score = POSITIVE_WORDS.get(token, 0) - NEGATIVE_WORDS.get(token, 0)
                if negate_next and token_score != 0:
                        token_score *= -1
                        negate_next = False

                score += token_score

        if score > 0:
                return score, "Positive"
        if score < 0:
                return score, "Negative"
        return 0, "Neutral"


def detect_timestamp(record: dict) -> str:
        for key in ("timestamp", "created_at", "date", "time"):
                value = record.get(key)
                if value:
                        return str(value)
        return ""


def extract_text(record: dict) -> str:
        for key in ("text", "post", "message", "content", "tweet", "body"):
                value = record.get(key)
                if value:
                        return str(value)
        return ""


def load_records(uploaded_file) -> list[dict]:
        filename = (uploaded_file.filename or "").lower()
        raw_bytes = uploaded_file.read()
        text = raw_bytes.decode("utf-8-sig", errors="replace")

        if filename.endswith(".csv"):
                reader = csv.DictReader(io.StringIO(text))
                return [dict(row) for row in reader]

        if filename.endswith(".json"):
                try:
                        payload = json.loads(text)
                        if isinstance(payload, dict):
                                for key in ("posts", "tweets", "data", "items", "records"):
                                        if isinstance(payload.get(key), list):
                                                return [dict(row) for row in payload[key]]
                                return [payload]
                        if isinstance(payload, list):
                                return [dict(row) for row in payload]
                except json.JSONDecodeError:
                        return [json.loads(line) for line in text.splitlines() if line.strip()]

        raise ValueError("Upload a .json or .csv file.")


def process_records(records: list[dict]) -> tuple[list[dict], dict]:
        rows = []
        labels = Counter()

        for index, record in enumerate(records, start=1):
                text = extract_text(record)
                cleaned_text = normalize_text(text)
                sentiment_score, sentiment_label = calculate_sentiment_score(text)

                post_id = record.get("post_id") or record.get("id") or record.get("tweet_id") or index
                timestamp = detect_timestamp(record)

                labels[sentiment_label] += 1
                rows.append(
                        {
                                "post_id": post_id,
                                "timestamp": timestamp,
                                "text": text,
                                "cleaned_text": cleaned_text,
                                "sentiment_score": sentiment_score,
                                "sentiment_label": sentiment_label,
                        }
                )

        summary = {
                "total_posts": len(rows),
                "positive": labels.get("Positive", 0),
                "neutral": labels.get("Neutral", 0),
                "negative": labels.get("Negative", 0),
        }
        return rows, summary


def serialize_results(rows: list[dict]) -> list[dict]:
    """Convert rows to JSON-serializable format."""
    return [
        {
            "post_id": str(row["post_id"]),
            "timestamp": row["timestamp"],
            "original_text": row["text"],
            "cleaned_text": row["cleaned_text"],
            "sentiment_score": row["sentiment_score"],
            "sentiment_label": row["sentiment_label"],
        }
        for row in rows
    ]


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        uploaded_file = request.files.get("file")
        if not uploaded_file or not uploaded_file.filename:
            return render_template_string(HTML_TEMPLATE, error="Please choose a JSON or CSV file.")

        try:
            records = load_records(uploaded_file)
            rows, summary = process_records(records)
            request.session_data = {"rows": rows, "summary": summary}
            return render_template_string(HTML_TEMPLATE, rows=rows, summary=summary)
        except Exception as exc:  # noqa: BLE001
            return render_template_string(HTML_TEMPLATE, error=str(exc))

    return render_template_string(HTML_TEMPLATE)


@app.route("/api/download-json", methods=["POST"])
def download_json():
    """Export processed sentiments as JSON."""
    data = request.get_json() or {}
    rows = data.get("rows", [])
    summary = data.get("summary", {})
    payload = {"summary": summary, "results": serialize_results(rows)}
    return jsonify(payload)


@app.route("/api/download-csv", methods=["POST"])
def download_csv():
    """Export processed sentiments as CSV."""
    data = request.get_json() or {}
    rows = data.get("rows", [])

    csv_buffer = io.StringIO()
    if rows:
        fieldnames = [
            "post_id",
            "timestamp",
            "original_text",
            "cleaned_text",
            "sentiment_score",
            "sentiment_label",
        ]
        writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "post_id": row["post_id"],
                    "timestamp": row["timestamp"],
                    "original_text": row["text"],
                    "cleaned_text": row["cleaned_text"],
                    "sentiment_score": row["sentiment_score"],
                    "sentiment_label": row["sentiment_label"],
                }
            )
    csv_data = csv_buffer.getvalue()
    return send_file(
        io.BytesIO(csv_data.encode("utf-8")),
        mimetype="text/csv",
        as_attachment=True,
        download_name="sentiment_results.csv",
    )


if __name__ == "__main__":
        port = int(os.environ.get("PORT", 5000))
        app.run(debug=True, host="0.0.0.0", port=port)