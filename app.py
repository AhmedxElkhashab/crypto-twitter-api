from flask import Flask, request, jsonify
import twint
import nest_asyncio
import pandas as pd
from textblob import TextBlob
import os

app = Flask(__name__)

# ÚÔÇä äÍá ãÔßáÉ asyncio ãÚ Twint
nest_asyncio.apply()

@app.route('/get', methods=['GET'])
def get_twitter_data():
    symbol = request.args.get("symbol")
    if not symbol:
        return jsonify({"error": "Please provide a symbol"}), 400

    try:
        # ÅÚÏÇÏ ÇáÈÍË Úä ÇáßáãÉ (ÇáÚãáÉ)
        c = twint.Config()
        c.Search = f"{symbol} crypto"
        c.Limit = 50   # ÚÏÏ ÇáÊÛÑíÏÇÊ Çááí åäÌíÈåÇ
        c.Pandas = True
        c.Hide_output = True
        twint.run.Search(c)

        # äÌãÚ ÇáäÊÇÆÌ İí DataFrame
        df = twint.storage.panda.Tweets_df

        if df.empty:
            return jsonify({
                "symbol": symbol,
                "tweets": 0,
                "likes": 0,
                "retweets": 0,
                "sentiment": 0,
                "engagement": 0
            })

        # äÍÓÈ ÚÏÏ ÇáÊÛÑíÏÇÊ æÇááÇíßÇÊ æÇáÑíÊæíÊ
        tweets_count = len(df)
        likes = df["nlikes"].sum()
        retweets = df["nretweets"].sum()
        replies = df["nreplies"].sum()

        # ÍÓÇÈ ÇáÜ Sentiment
        sentiment_scores = [TextBlob(str(txt)).sentiment.polarity for txt in df["tweet"]]
        avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0

        # ÍÓÇÈ ÇáÜ Engagement
        engagement = likes + retweets + replies

        return jsonify({
            "symbol": symbol,
            "tweets": int(tweets_count),
            "likes": int(likes),
            "retweets": int(retweets),
            "sentiment": round(avg_sentiment, 3),
            "engagement": int(engagement)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
