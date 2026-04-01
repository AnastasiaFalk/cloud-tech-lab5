import json
import boto3
import os
import urllib.request
from datetime import datetime

s3 = boto3.client("s3")
translate = boto3.client("translate", region_name="eu-central-1")

BUCKET = os.environ.get("BUCKET_NAME")


def handler(event, context):
    try:
        key = "latest.json"

        # API Gateway виклик
        if "requestContext" in event:

            query = event.get("queryStringParameters", {}) or {}
            lang = query.get("lang", "uk")

            obj = s3.get_object(Bucket=BUCKET, Key=key)
            data = json.loads(obj["Body"].read())

            weather_all = data["weather"]
            current = weather_all["current_weather"]

            # весь дайджест
            text = (
                f"Weather report: "
                f"Latitude {weather_all['latitude']}, "
                f"Longitude {weather_all['longitude']}, "
                f"Elevation {weather_all['elevation']} meters. "
                f"Current weather: "
                f"Time {current['time']}, "
                f"Temperature {current['temperature']} °C, "
                f"Wind speed {current['windspeed']} km/h, "
                f"Wind direction {current['winddirection']} degrees."
            )

            result = translate.translate_text(
                Text=text,
                SourceLanguageCode="en",
                TargetLanguageCode=lang
            )

            translated = result["TranslatedText"]

            return {
                "statusCode": 200,
                "body": json.dumps({
                    "s3_key": key,
                    "data": data,
                    "translated": translated
                }, ensure_ascii=False)
            }

        # EventBridge виклик (оновлення даних)
        with urllib.request.urlopen(
            "https://api.open-meteo.com/v1/forecast?latitude=50&longitude=30&current_weather=true"
        ) as response:
            weather = json.loads(response.read().decode())

        s3.put_object(
            Bucket=BUCKET,
            Key=key,
            Body=json.dumps({
                "timestamp": datetime.now().isoformat(),
                "weather": weather
            })
        )

        return {"status": "updated"}

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}, ensure_ascii=False)
        }