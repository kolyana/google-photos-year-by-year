# Google Photos Year-by-Year Backup Tool

A simple command-line tool that downloads your Google Photos organized by year to your local disk. Perfect for creating backups of your photo library.

## Features

- 🔐 Simple OAuth2 authentication with Google
- 📅 Automatically organizes photos by year
- 📥 Downloads all photos to local disk
- 📁 Creates organized folder structure
- 🚀 Fast and efficient downloads with progress bars
- 💾 No web interface - pure command-line tool

## Prerequisites

1. **Google Cloud Project**: You need to create a Google Cloud project and enable the Google Photos API
2. **OAuth2 Credentials**: Download your OAuth2 client credentials from Google Cloud Console
3. **Python 3.8+**: Make sure you have Python 3.8 or higher installed

## Setup Instructions

### 1. Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Photos API
4. Go to "Credentials" and create OAuth2 client credentials
5. Download the `client_secret.json` file
6. Place it in the project root directory

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Backup Tool

```bash
python simple_backup.py
```

## Usage

1. **Run the script**: `python simple_backup.py`
2. **Authenticate**: Follow the prompts to authenticate with Google
3. **Choose backup location**: Enter your preferred backup directory
4. **Confirm backup**: Review the summary and confirm
5. **Wait for completion**: The tool will download all photos organized by year

## What You Get

The tool creates a folder structure like this:

```
google_photos_backup/
├── 2024/
│   ├── 20240115_143022_IMG_001.jpg
│   ├── 20240120_091500_IMG_002.jpg
│   └── ...
├── 2023/
│   ├── 20230101_120000_IMG_003.jpg
│   ├── 20230615_180000_IMG_004.jpg
│   └── ...
└── 2022/
    ├── 20220101_000000_IMG_005.jpg
    └── ...
```

## File Naming

Photos are automatically renamed with timestamps:
- Format: `YYYYMMDD_HHMMSS_original_filename.ext`
- This ensures unique filenames and chronological ordering
- Original filenames are preserved

## Project Structure

```
google-photos-year-by-year/
├── simple_backup.py      # Main backup script
├── requirements.txt      # Python dependencies
├── client_secret.json   # Google OAuth credentials (you provide this)
└── README.md           # This file
```

## Security Notes

- Never commit your `client_secret.json` file
- The tool only requests read-only access to your photos
- All authentication is handled locally
- No data is sent to external servers

## Troubleshooting

- **Authentication Issues**: Make sure your OAuth2 credentials are correct
- **API Quotas**: Google Photos API has daily quotas, check your usage
- **Large Libraries**: For very large photo libraries, downloads may take time
- **Network Issues**: The tool includes rate limiting to be respectful to Google's servers

## Example Output

```
🚀 Google Photos Simple Backup Tool
==================================================
🔐 Starting Google authentication...

📱 Please visit this URL to authorize the app:
🔗 https://accounts.google.com/oauth/authorize?...

💡 After authorization, you'll get a code. Copy it and paste it below.

📝 Enter the authorization code: 4/0AfJohXn...

✅ Authentication successful!

📁 Enter backup directory path (or press Enter for './google_photos_backup'): 

📁 Backup directory: /Users/username/google_photos_backup

📸 Fetching your photos...
   📄 Fetching page 1...
   ✅ Found 100 photos on page 1
   📄 Fetching page 2...
   ✅ Found 100 photos on page 2
🎉 Total photos found: 150

📅 Organizing photos by year...
📊 Photos organized into 3 years:
   2024: 50 photos
   2023: 75 photos
   2022: 25 photos

📊 Summary:
   Total photos: 150
   Years: 3
   Backup location: /Users/username/google_photos_backup

❓ Proceed with backup? (y/N): y

💾 Starting backup to: ./google_photos_backup

📁 Processing year 2024 (50 photos)...
Downloading 2024: 100%|██████████| 50/50 [00:30<00:00,  1.67 photo/s]
   ✅ Year 2024: 50/50 photos downloaded

📁 Processing year 2023 (75 photos)...
Downloading 2023: 100%|██████████| 75/75 [00:45<00:00,  1.67 photo/s]
   ✅ Year 2023: 75/75 photos downloaded

📁 Processing year 2022 (25 photos)...
Downloading 2022: 100%|██████████| 25/25 [00:15<00:00,  1.67 photo/s]
   ✅ Year 2022: 25/25 photos downloaded

🎉 Backup completed! Total photos downloaded: 150

🎯 Backup Summary:
   Photos downloaded: 150
   Time taken: 90.5 seconds
   Backup location: /Users/username/google_photos_backup

✅ Backup completed successfully!
```

## License

MIT License - feel free to use and modify as needed.
