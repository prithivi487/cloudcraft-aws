import json
import boto3
import os
from io import BytesIO
from PIL import Image

s3_client = boto3.client("s3")

# 🎯 Configuration
THUMBNAIL_SIZE = (200, 200)
OUTPUT_BUCKET = os.environ["OUTPUT_BUCKET"]
SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png"}


def lambda_handler(event, context):
    """⚡ Triggered by S3 PUT event — resizes image to thumbnail."""
    try:
        # 📨 Extract bucket & key from the S3 event
        record = event["Records"][0]["s3"]
        source_bucket = record["bucket"]["name"]
        source_key = record["object"]["key"]

        # 🔍 Validate file extension
        ext = os.path.splitext(source_key)[1].lower()
        if ext not in SUPPORTED_FORMATS:
            print(f"⏭️ Skipping unsupported file: {source_key}")
            return {"statusCode": 200, "body": "Skipped — unsupported format"}

        print(f"📥 Processing: s3://{source_bucket}/{source_key}")

        # 📥 Download image from S3
        response = s3_client.get_object(Bucket=source_bucket, Key=source_key)
        image = Image.open(BytesIO(response["Body"].read()))

        # 🖼️ Resize to thumbnail
        image.thumbnail(THUMBNAIL_SIZE)

        # 💾 Save to buffer
        buffer = BytesIO()
        img_format = "JPEG" if ext in {".jpg", ".jpeg"} else "PNG"
        image.save(buffer, img_format)
        buffer.seek(0)

        # 📤 Upload thumbnail to output bucket
        output_key = f"thumbnails/{os.path.basename(source_key)}"
        s3_client.put_object(
            Bucket=OUTPUT_BUCKET,
            Key=output_key,
            Body=buffer,
            ContentType=f"image/{img_format.lower()}",
        )

        print(f"✅ Thumbnail saved: s3://{OUTPUT_BUCKET}/{output_key}")
        return {"statusCode": 200, "body": f"Processed {source_key}"}

    except Exception as e:
        print(f"❌ Error processing image: {str(e)}")
        raise
