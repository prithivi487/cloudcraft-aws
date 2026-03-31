# ☁️ AWS Cloud Projects Portfolio

> A collection of hands-on AWS cloud projects demonstrating real-world architectures, serverless design patterns, and cloud-native best practices. 🚀

---

## 📂 Projects

| # | Project | AWS Services | Architecture | Status |
|---|---------|-------------|--------------|--------|
| 1 | [🖼️ Event-Driven Image Processing Pipeline](./aws-image-processing-pipeline/) | S3, Lambda, IAM, CloudWatch | Serverless, Event-Driven | ✅ Complete |
| 2 | 🔜 *Coming Soon* | — | — | 🚧 Planned |
| 3 | 🔜 *Coming Soon* | — | — | 🚧 Planned |

---

## 🏗️ Project 1 — Event-Driven Image Processing Pipeline

**Problem:** Companies need to automatically process uploaded images without managing servers.

**Solution:** A fully serverless pipeline — upload an image to S3, Lambda auto-resizes it to a thumbnail, and stores it in an output bucket.

```
👤 User → 📥 S3 Input Bucket → ⚡ Lambda (Pillow) → 📤 S3 Output Bucket
                                       ↓
                                 📊 CloudWatch Logs
```

**Key Highlights:**
- 🔄 Fully event-driven (zero polling)
- ⚡ Serverless & auto-scaling
- 🔐 Least-privilege IAM design
- 📊 CloudWatch monitoring built-in
- 💰 Runs within AWS Free Tier

👉 [**View Full Guide →**](./aws-image-processing-pipeline/)

---

## 🎯 About This Repository

This repo is structured as a **mono-repo** where each project lives in its own folder with:

- 📖 A detailed `README.md` with step-by-step instructions
- 🐍 Source code (Lambda functions, scripts, etc.)
- 🔐 IAM policy templates
- 🧪 Test event samples
- 📐 Architecture diagrams

### 📁 Repository Structure

```
ROOT/
├── README.md                              ← 📖 You are here (Portfolio overview)
├── aws-image-processing-pipeline/         ← 🖼️ Project 1
│   ├── README.md                          ← 📖 Full implementation guide
│   ├── lambda/
│   │   ├── lambda_function.py             ← 🐍 Lambda function code
│   │   └── test-event.json                ← 🧪 Sample S3 test event
│   ├── iam-policy.json                    ← 🔐 Least-privilege IAM policy
│   ├── .gitignore
│   └── LICENSE
├── project-2-folder/                      ← 🔜 Future project
└── project-3-folder/                      ← 🔜 Future project
```

---

## 🛠️ Tech Stack

- ☁️ **Cloud:** Amazon Web Services (AWS)
- 🐍 **Languages:** Python 3.9+
- 📦 **Libraries:** Pillow, Boto3
- 🏗️ **Architecture:** Serverless, Event-Driven
- 🔐 **Security:** IAM Least-Privilege, S3 Encryption

---

## 🚀 Getting Started

Each project folder has its own `README.md` with complete step-by-step instructions. Just:

1. Navigate to the project folder 📂
2. Follow the guide from start to finish 📖
3. All projects are designed to run within the **AWS Free Tier** 💰

---

## 📄 License

All projects are open source under the [MIT License](./aws-image-processing-pipeline/LICENSE). 📝

---

> ⭐ **Star this repo** if you find it helpful! More projects coming soon. 🚀
