# 🚀 Event-Driven Image Processing Pipeline (AWS)

> **Project 1** — A fully serverless, event-driven image processing pipeline built on AWS. Upload an image to S3, and Lambda automatically resizes it into a thumbnail and stores it in an output bucket. Zero servers. Infinite scale. 🎯

---

## 📋 Table of Contents

1. [Architecture Overview](#-architecture-overview)
2. [AWS Services Used](#-aws-services-used)
3. [Prerequisites](#-prerequisites)
4. [Step 1 — Create S3 Buckets](#-step-1--create-s3-buckets-)
5. [Step 2 — Create IAM Role for Lambda](#-step-2--create-iam-role-for-lambda-)
6. [Step 3 — Prepare Lambda Deployment Package](#-step-3--prepare-lambda-deployment-package-)
7. [Step 4 — Create the Lambda Function](#-step-4--create-the-lambda-function-)
8. [Step 5 — Configure S3 Event Trigger](#-step-5--configure-s3-event-trigger-)
9. [Step 6 — Enable CloudWatch Logging](#-step-6--enable-cloudwatch-logging-)
10. [Step 7 — Testing the Pipeline](#-step-7--testing-the-pipeline-)
11. [Troubleshooting](#-troubleshooting-)
12. [Best Practices](#-best-practices-)
13. [Cost Estimation](#-cost-estimation-)
14. [Cleanup](#-cleanup-)
15. [Learning Outcomes](#-learning-outcomes)

---

## 🏗️ Architecture Overview

```
┌──────────┐       ┌──────────────────┐       ┌──────────────────┐       ┌───────────────────┐
│          │       │                  │       │                  │       │                   │
│  👤 User │──────▶│  📥 Input S3     │──────▶│  ⚡ AWS Lambda   │──────▶│  📤 Output S3     │
│          │ Upload│  Bucket          │Trigger│  (Python +       │ Save  │  Bucket           │
│          │ Image │                  │ Event │   Pillow)        │Thumb  │  (Thumbnails)     │
└──────────┘       └──────────────────┘       └────────┬─────────┘       └───────────────────┘
                                                       │
                                                       │ Logs 📝
                                                       ▼
                                              ┌──────────────────┐
                                              │  📊 CloudWatch   │
                                              │  Logs & Metrics  │
                                              └──────────────────┘
```

**Flow:**
1. 👤 User uploads an image to the **Input S3 Bucket**
2. 📨 S3 fires a **PUT event notification**
3. ⚡ **Lambda function** is triggered automatically
4. 🖼️ Lambda downloads the image, **resizes it to a thumbnail** (200×200)
5. 💾 Thumbnail is saved to the **Output S3 Bucket**
6. 📊 All logs are sent to **CloudWatch**

---

## 🛠️ AWS Services Used

| Service | Purpose | Free Tier? |
|---------|---------|------------|
| 🪣 **Amazon S3** | Store original + processed images | ✅ 5 GB |
| ⚡ **AWS Lambda** | Serverless image processing | ✅ 1M requests/month |
| 🔐 **IAM** | Permissions & role management | ✅ Always free |
| 📊 **CloudWatch** | Logging & monitoring | ✅ 5 GB logs |
| 📧 **SNS** *(optional)* | Email notifications | ✅ 1,000 emails |

---

## ✅ Prerequisites

Before you begin, make sure you have:

- [ ] 🌐 An **AWS Account** ([Sign up here](https://aws.amazon.com/free/)) 🆓
- [ ] 💻 **Python 3.9+** installed locally ([Download](https://www.python.org/downloads/)) 🐍
- [ ] 🖼️ A **sample image** (`.jpg` or `.png`) for testing 📸
- [ ] 📦 **pip** (Python package manager) installed
- [ ] 🧠 Basic understanding of AWS Console navigation

> 💡 **Tip:** Everything in this guide stays within the **AWS Free Tier** if you're a new account! 🎉

---

## 🪣 Step 1 — Create S3 Buckets 📦

We need **two** buckets: one for original uploads, one for processed thumbnails.

### 1.1 — Create the Input Bucket (Original Images)

1. 🌐 Open the **AWS Management Console** → search for **S3** → click **S3**
2. Click **"Create bucket"** 🟠
3. Fill in the details:
   - **Bucket name:** `my-image-input-bucket-<your-unique-id>` *(e.g., `my-image-input-bucket-12345`)* 🏷️
   - **AWS Region:** `us-east-1` *(or your preferred region)* 🌍
   - **Object Ownership:** ACLs disabled *(recommended)* ✅
   - **Block Public Access:** ✅ Keep **ALL checked** (block all public access) 🔒
   - **Bucket Versioning:** Disabled *(for now)* ⏸️
   - **Encryption:** SSE-S3 *(default)* 🔐
4. Click **"Create bucket"** 🎉

### 1.2 — Create the Output Bucket (Thumbnails)

1. Click **"Create bucket"** again 🟠
2. Fill in the details:
   - **Bucket name:** `my-image-output-bucket-<your-unique-id>` *(e.g., `my-image-output-bucket-12345`)* 🏷️
   - **AWS Region:** Same region as input bucket ⚠️ **IMPORTANT!**
   - All other settings: **same as input bucket** ✅
3. Click **"Create bucket"** 🎉

> ⚠️ **Critical:** Both buckets **MUST** be in the **same AWS region** as your Lambda function! Otherwise, you'll get cross-region latency and extra costs. 💸

> 🏷️ **Naming Rule:** S3 bucket names are **globally unique**. Add random numbers or your initials to avoid conflicts!

---

## 🔐 Step 2 — Create IAM Role for Lambda 🛡️

Lambda needs **permission** to read from the input bucket, write to the output bucket, and send logs to CloudWatch.

### 2.1 — Create the Role

1. 🌐 Open **AWS Console** → search for **IAM** → click **IAM**
2. In the left sidebar, click **"Roles"** 👈
3. Click **"Create role"** 🟠
4. Select:
   - **Trusted entity type:** ✅ AWS service
   - **Use case:** ✅ Lambda
5. Click **"Next"** ➡️

### 2.2 — Attach Permissions Policies

6. Search and **check** ✅ these policies:
   - `AmazonS3FullAccess` 🪣 *(for reading/writing S3)*
   - `AWSLambdaBasicExecutionRole` ⚡ *(for CloudWatch logs)*
7. Click **"Next"** ➡️

### 2.3 — Name and Create

8. **Role name:** `lambda-image-processing-role` 🏷️
9. **Description:** `Role for Lambda to process images from S3 and write thumbnails` 📝
10. Review the two policies are attached ✅
11. Click **"Create role"** 🎉

> 🔒 **Production Best Practice:** In production, **never** use `AmazonS3FullAccess`. Instead, create a **custom policy** with least-privilege access. Here's what it should look like:

<details>
<summary>🔐 Click to see the Least-Privilege Custom Policy (Recommended for Production)</summary>

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::my-image-input-bucket-<your-unique-id>/*"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:PutObject"],
      "Resource": "arn:aws:s3:::my-image-output-bucket-<your-unique-id>/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    }
  ]
}
```

To use this: IAM → Policies → Create Policy → JSON tab → paste above → name it `lambda-image-processing-policy` → attach it to the role instead of `AmazonS3FullAccess`. 🛡️

</details>

---

## 📦 Step 3 — Prepare Lambda Deployment Package 🐍

AWS Lambda doesn't include the **Pillow** library by default. We need to package it with our code.

### 3.1 — Create Project Files Locally

Create a folder on your computer and set up the project:

```bash
mkdir image-processor
cd image-processor
```

### 3.2 — Install Pillow into the Project Folder

> ⚠️ **Critical:** Lambda runs on **Amazon Linux**. You must install the **Linux-compatible** version of Pillow, even if you're developing on Windows or macOS!

**On Windows/macOS (cross-platform install):** 🪟🍎
```bash
pip install --platform manylinux2014_x86_64 --only-binary=:all: -t . Pillow
```

**On Amazon Linux / Linux x86_64:** 🐧
```bash
pip install Pillow -t .
```

> 📌 The `-t .` flag installs Pillow **into the current directory** (not globally). This is required for Lambda packaging! 📦
>
> 🚨 If you install Pillow normally on Windows/macOS (without `--platform`), you'll get `cannot import name '_imaging' from 'PIL'` at runtime because the native C extensions won't match Lambda's Linux environment.

### 3.3 — Create the Lambda Function Code

Create a file called `lambda_function.py` in the same folder:

```python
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
```

### 3.4 — Create the ZIP Deployment Package

**On Windows (PowerShell):** 🪟
```powershell
Compress-Archive -Path * -DestinationPath ../lambda-deployment.zip
```

**On macOS/Linux:** 🐧
```bash
zip -r ../lambda-deployment.zip .
```

> ⚠️ **Important:** The ZIP must contain `lambda_function.py` and the Pillow library **at the root level** — NOT inside a subfolder! 📂

Your ZIP structure should look like:
```
lambda-deployment.zip
├── lambda_function.py    ← 🐍 Your code
├── PIL/                  ← 🖼️ Pillow library
├── Pillow-*.dist-info/
└── ... (other Pillow files)
```

---

## ⚡ Step 4 — Create the Lambda Function 🔧

### 4.1 — Create the Function

1. 🌐 Open **AWS Console** → search for **Lambda** → click **Lambda**
2. Click **"Create function"** 🟠
3. Select **"Author from scratch"** ✅
4. Fill in:
   - **Function name:** `image-processing-function` 🏷️
   - **Runtime:** `Python 3.9` 🐍 *(or Python 3.11/3.12)*
   - **Architecture:** `x86_64` 💻
   - **Execution role:** ✅ "Use an existing role"
   - **Existing role:** `lambda-image-processing-role` 🔐
5. Click **"Create function"** 🎉

### 4.2 — Upload the Deployment Package

6. On the function page, scroll to **"Code source"** section 📝
7. Click **"Upload from"** → **".zip file"** 📦
8. Upload your `lambda-deployment.zip` file ⬆️
9. Click **"Save"** 💾

### 4.3 — Configure Environment Variables

10. Go to **"Configuration"** tab → **"Environment variables"** 🌍
11. Click **"Edit"** → **"Add environment variable"**
12. Add:
    - **Key:** `OUTPUT_BUCKET` 🔑
    - **Value:** `my-image-output-bucket-<your-unique-id>` 📝
13. Click **"Save"** 💾

### 4.4 — Increase Timeout & Memory

14. Go to **"Configuration"** tab → **"General configuration"** ⚙️
15. Click **"Edit"**
16. Set:
    - **Memory:** `256 MB` 🧠 *(images need more memory)*
    - **Timeout:** `30 seconds` ⏱️ *(large images take time)*
17. Click **"Save"** 💾

> 💡 **Why 256 MB?** Image processing is memory-intensive. The default 128 MB will cause `MemoryError` for larger images! 🧠💥

---

## 🔔 Step 5 — Configure S3 Event Trigger 📨

This is the magic ✨ — S3 will **automatically** invoke Lambda when an image is uploaded!

### 5.1 — Add the Trigger

1. On your Lambda function page, click **"Add trigger"** 🟠
2. Select **"S3"** from the dropdown 🪣
3. Configure:
   - **Bucket:** `my-image-input-bucket-<your-unique-id>` 📥
   - **Event types:** ✅ `PUT` *(triggers on upload)*
   - **Prefix:** *(leave empty or use `uploads/`)* 📂
   - **Suffix:** `.jpg` 🖼️
4. ✅ Check the **recursive invocation acknowledgment** box ⚠️
5. Click **"Add"** 🎉

> 🔁 **Want multiple formats?** You'll need to add **separate triggers** for `.png`, `.jpeg`, etc. — or leave the suffix **empty** to trigger on ALL files (then filter in code). 🎯

> ⚠️ **Warning:** NEVER set the output bucket as the same as the input bucket — this creates an **infinite loop** of Lambda invocations and will 💸 cost you money! 🔄♾️

---

## 📊 Step 6 — Enable CloudWatch Logging 📝

Good news — if you attached `AWSLambdaBasicExecutionRole` **or** a custom policy that includes `logs:CreateLogGroup`, `logs:CreateLogStream`, and `logs:PutLogEvents`, CloudWatch logging is **already enabled!** 🎉

> ⚠️ **Note:** The log group is **NOT pre-created**. It will be automatically created by Lambda on the **first invocation**. Don't worry if you don't see it yet!

### 6.1 — Verify Logs Are Working

1. 🌐 Open **AWS Console** → search for **CloudWatch** → click **CloudWatch**
2. In the left sidebar, click **"Log groups"** 📋
3. Look for: `/aws/lambda/image-processing-function` 🔍
4. If it exists → ✅ Logging is active!
5. If not → **run a test invocation first** (see Step 7) — the log group will appear after the first execution ⏳

### 6.2 — (Optional) Set Log Retention 🗓️

By default, CloudWatch logs are kept **forever** 💸. Set a retention period:

1. Click on the log group `/aws/lambda/image-processing-function`
2. Click **"Actions"** → **"Edit retention setting"** ⚙️
3. Set to **30 days** *(or your preference)* 📅
4. Click **"Save"** 💾

> 💰 **Cost Tip:** Setting log retention to 30 days prevents unexpected CloudWatch charges! Logs can add up fast. 📈

---

## 🧪 Step 7 — Testing the Pipeline 🔬

### 7.1 — Test with a Sample Upload

1. 🌐 Open **S3** in the AWS Console
2. Click on your **input bucket** (`my-image-input-bucket-<your-unique-id>`) 📥
3. Click **"Upload"** ⬆️
4. Select a `.jpg` image from your computer 🖼️
5. Click **"Upload"** 🚀

### 7.2 — Verify the Thumbnail

6. Open your **output bucket** (`my-image-output-bucket-<your-unique-id>`) 📤
7. Navigate to the `thumbnails/` folder 📂
8. You should see your resized image! 🎉🖼️
9. Download it and verify the size is ~200×200 pixels 📏

### 7.3 — Check CloudWatch Logs

10. Open **CloudWatch** → **Log groups** → `/aws/lambda/image-processing-function` 📊
11. Click the **latest log stream** 🕐
12. You should see:
    ```
    📥 Processing: s3://my-image-input-bucket-12345/photo.jpg
    ✅ Thumbnail saved: s3://my-image-output-bucket-12345/thumbnails/photo.jpg
    ```

### 7.4 — Test with Lambda Console (Manual Test)

You can also test directly from the Lambda console:

1. Go to **Lambda** → your function → **"Test"** tab 🧪
2. Create a new test event with this JSON:

```json
{
  "Records": [
    {
      "s3": {
        "bucket": {
          "name": "my-image-input-bucket-<your-unique-id>"
        },
        "object": {
          "key": "test-image.jpg"
        }
      }
    }
  ]
}
```

3. ⚠️ Make sure `test-image.jpg` **actually exists** in your input bucket first!
4. Click **"Test"** ▶️
5. Check the **Execution result** for success ✅ or errors ❌

---

## 🔧 Troubleshooting 🐛

### ❌ Common Errors & Fixes

| # | Error 🚨 | Cause 🔍 | Fix 🔧 |
|---|----------|----------|---------|
| 1 | `Access Denied` | IAM role missing S3 permissions | ✅ Verify `AmazonS3FullAccess` is attached to the role |
| 2 | `No module named 'PIL'` | Pillow not in ZIP package | ✅ Re-run `pip install Pillow -t .` and re-zip |
| 3 | `Task timed out after 3s` | Default timeout too low | ✅ Increase timeout to 30s in Lambda config |
| 4 | `MemoryError` | Default 128 MB too low | ✅ Increase memory to 256 MB or 512 MB |
| 5 | Lambda not triggering | S3 event not configured | ✅ Check trigger exists on Lambda page |
| 6 | `KeyError: 'Records'` | Wrong test event format | ✅ Use the test JSON from Step 7.4 |
| 7 | Thumbnail not in output bucket | Wrong `OUTPUT_BUCKET` env var | ✅ Check environment variable matches output bucket name |
| 8 | `InvalidImageError` | Uploaded file is not a valid image | ✅ Ensure you're uploading a real `.jpg`/`.png` file |
| 9 | `cannot import name '_imaging' from 'PIL'` | Pillow installed for Windows/macOS instead of Linux | ✅ Reinstall with `pip install --platform manylinux2014_x86_64 --only-binary=:all: -t . Pillow` |

### 🔍 Debugging Steps

1. **Always check CloudWatch Logs first!** 📊
   - Lambda → Monitor tab → "View CloudWatch logs" 🔗
2. **Check the Lambda execution result** ⚡
   - Look for `errorMessage` and `errorType` in the response
3. **Verify IAM permissions** 🔐
   - IAM → Roles → `lambda-image-processing-role` → check attached policies
4. **Test with a small image first** 🖼️
   - Use a < 1 MB image to rule out timeout/memory issues
5. **Check S3 event configuration** 🔔
   - S3 → Input bucket → Properties → Event notifications

---

## 🏆 Best Practices 📚

### 🔐 Security
- ✅ Use **least-privilege IAM policies** — never use `*FullAccess` in production 🛡️
- ✅ Enable **S3 bucket encryption** (SSE-S3 or SSE-KMS) 🔒
- ✅ Keep **Block Public Access** enabled on both buckets 🚫
- ✅ Enable **S3 bucket versioning** for the output bucket 📋
- ✅ Rotate IAM credentials regularly 🔄

### ⚡ Performance
- ✅ Set Lambda **memory to 256–512 MB** for image processing 🧠
- ✅ Keep Lambda and S3 in the **same region** 🌍
- ✅ Use **environment variables** for configuration (not hardcoded values) 🌍
- ✅ Set appropriate **timeout** (30s for images) ⏱️

### 💰 Cost Optimization
- ✅ Set **CloudWatch log retention** to 30 days 📅
- ✅ Use **S3 Lifecycle policies** to auto-delete old thumbnails 🗑️
- ✅ Monitor Lambda **invocation count** and **duration** 📈
- ✅ Use **S3 Intelligent-Tiering** for infrequently accessed images 💾

### 🛠️ Reliability
- ✅ Add **error handling** in Lambda code (try/except) 🐛
- ✅ Enable **Dead Letter Queue (DLQ)** for failed invocations 📬
- ✅ Use **Lambda versioning and aliases** for safe deployments 🏷️
- ✅ Test with various image sizes and formats 🧪

### 📊 Monitoring
- ✅ Set up **CloudWatch Alarms** for Lambda errors 🚨
- ✅ Monitor **S3 bucket size** to track storage growth 📦
- ✅ Track **Lambda concurrent executions** 📈
- ✅ Enable **AWS X-Ray** for tracing (optional) 🔬

---

## 💰 Cost Estimation 🧮

For a small-scale project (within Free Tier):

| Service | Free Tier Allowance | Estimated Monthly Cost |
|---------|---------------------|----------------------|
| 🪣 S3 | 5 GB storage, 20K GET, 2K PUT | **$0.00** ✅ |
| ⚡ Lambda | 1M requests, 400K GB-seconds | **$0.00** ✅ |
| 📊 CloudWatch | 5 GB logs ingestion | **$0.00** ✅ |
| **Total** | | **$0.00** 🎉 |

> 💡 Free Tier lasts **12 months** for new AWS accounts. After that, costs are minimal for low-volume usage (~$0.01–$0.10/month). 💸

---

## 🧹 Cleanup 🗑️

To avoid unexpected charges, delete resources when done:

1. **🪣 Empty & Delete S3 Buckets:**
   - S3 → Select bucket → "Empty" → then "Delete" *(repeat for both buckets)*
2. **⚡ Delete Lambda Function:**
   - Lambda → Functions → Select `image-processing-function` → Actions → Delete
3. **🔐 Delete IAM Role:**
   - IAM → Roles → Select `lambda-image-processing-role` → Delete
4. **📊 Delete CloudWatch Log Group:**
   - CloudWatch → Log groups → Select `/aws/lambda/image-processing-function` → Actions → Delete

> ⚠️ **Always empty S3 buckets before deleting them!** You can't delete a bucket that contains objects. 🪣

---

## 🎓 Learning Outcomes

After completing this project, you will understand:

- ✅ **Event-driven architecture** — how S3 events trigger Lambda 📨
- ✅ **Serverless design** — no servers to manage, auto-scaling ⚡
- ✅ **AWS service integration** — S3 + Lambda + IAM + CloudWatch 🔗
- ✅ **IAM role design** — least-privilege permissions 🔐
- ✅ **Cloud monitoring** — using CloudWatch for debugging 📊
- ✅ **Python packaging** — bundling dependencies for Lambda 📦

---

## 🚀 Future Enhancements

Want to take this further? Here are some ideas:

- 📧 Add **SNS notifications** when processing completes
- 🏷️ Use **Amazon Rekognition** to auto-tag images with AI
- 🌐 Add an **API Gateway** endpoint for direct uploads
- 📱 Build a **frontend** with S3 static website hosting
- 🔄 Add **multiple thumbnail sizes** (small, medium, large)
- 📊 Create a **CloudWatch Dashboard** for monitoring
- 🏗️ Convert to **Infrastructure as Code** with CloudFormation or Terraform

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE). 📝

---

> 🌟 **If you found this helpful, give it a ⭐ on GitHub!** Happy building! 🚀☁️
