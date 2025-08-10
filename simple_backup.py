#!/usr/bin/env python3
"""
Simple Google Photos Backup Script
Downloads all photos organized by year to local disk
"""

import os
import json
import time
from datetime import datetime
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import requests
from tqdm import tqdm

class SimpleGooglePhotosBackup:
    def __init__(self):
        self.client_secret_file = 'client_secret.json'
        self.scopes = ['https://www.googleapis.com/auth/photoslibrary.readonly']
        self.redirect_uri = 'http://localhost:8080'
        self.base_url = 'https://photoslibrary.googleapis.com/v1'
        
        # Load client configuration
        try:
            with open(self.client_secret_file, 'r') as f:
                self.client_config = json.load(f)
        except FileNotFoundError:
            print(f"❌ Error: '{self.client_secret_file}' not found!")
            print("Please download it from Google Cloud Console and place it in the project root.")
            exit(1)
    
    def authenticate(self):
        """Simple OAuth2 authentication flow"""
        print("🔐 Starting Google authentication...")
        
        try:
            flow = Flow.from_client_secrets_file(
                self.client_secret_file,
                scopes=self.scopes,
                redirect_uri=self.redirect_uri
            )
            
            # Generate authorization URL
            auth_url, _ = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                prompt='consent'
            )
            
            print(f"\n📱 Please visit this URL to authorize the app:")
            print(f"🔗 {auth_url}")
            print(f"\n💡 After authorization, you'll get a code. Copy it and paste it below.")
            
            # Get authorization code from user
            code = input("\n📝 Enter the authorization code: ").strip()
            
            # Exchange code for tokens
            flow.fetch_token(code=code)
            credentials = flow.credentials
            
            print("✅ Authentication successful!")
            return credentials.token
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return None
    
    def get_all_photos(self, access_token):
        """Get all photos from Google Photos"""
        print("📸 Fetching your photos...")
        
        all_photos = []
        page_token = None
        page_count = 0
        
        while True:
            page_count += 1
            print(f"   📄 Fetching page {page_count}...")
            
            # Build request body
            request_body = {
                'pageSize': 100,  # Maximum allowed
                'filters': {
                    'mediaTypeFilter': {
                        'mediaTypes': ['PHOTO']
                    }
                }
            }
            
            if page_token:
                request_body['pageToken'] = page_token
            
            # Make API request
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            try:
                response = requests.post(
                    f"{self.base_url}/mediaItems:search",
                    headers=headers,
                    json=request_body
                )
                response.raise_for_status()
                data = response.json()
                
                # Extract media items
                media_items = data.get('mediaItems', [])
                all_photos.extend(media_items)
                
                print(f"   ✅ Found {len(media_items)} photos on page {page_count}")
                
                # Check if there are more pages
                page_token = data.get('nextPageToken')
                if not page_token:
                    break
                
                # Rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                print(f"   ❌ Error fetching page {page_count}: {e}")
                break
        
        print(f"🎉 Total photos found: {len(all_photos)}")
        return all_photos
    
    def organize_photos_by_year(self, photos):
        """Organize photos by year"""
        print("📅 Organizing photos by year...")
        
        photos_by_year = {}
        
        for photo in photos:
            creation_time = photo.get('mediaMetadata', {}).get('creationTime')
            if creation_time:
                try:
                    dt = datetime.fromisoformat(creation_time.replace('Z', '+00:00'))
                    year = dt.year
                    
                    if year not in photos_by_year:
                        photos_by_year[year] = []
                    
                    photos_by_year[year].append(photo)
                    
                except ValueError:
                    continue
        
        # Sort years and photos within each year
        for year in photos_by_year:
            photos_by_year[year].sort(
                key=lambda x: x.get('mediaMetadata', {}).get('creationTime', ''),
                reverse=True
            )
        
        print(f"📊 Photos organized into {len(photos_by_year)} years:")
        for year in sorted(photos_by_year.keys(), reverse=True):
            print(f"   {year}: {len(photos_by_year[year])} photos")
        
        return photos_by_year
    
    def download_photos(self, access_token, photos_by_year, backup_dir):
        """Download all photos organized by year"""
        print(f"\n💾 Starting backup to: {backup_dir}")
        
        total_downloaded = 0
        
        for year in sorted(photos_by_year.keys(), reverse=True):
            photos = photos_by_year[year]
            year_dir = os.path.join(backup_dir, str(year))
            
            print(f"\n📁 Processing year {year} ({len(photos)} photos)...")
            
            # Create year directory
            os.makedirs(year_dir, exist_ok=True)
            
            # Download photos for this year
            downloaded_count = self._download_year_photos(access_token, photos, year_dir)
            total_downloaded += downloaded_count
            
            print(f"   ✅ Year {year}: {downloaded_count}/{len(photos)} photos downloaded")
        
        print(f"\n🎉 Backup completed! Total photos downloaded: {total_downloaded}")
        return total_downloaded
    
    def _download_year_photos(self, access_token, photos, year_dir):
        """Download photos for a specific year"""
        downloaded_count = 0
        
        for i, photo in enumerate(tqdm(photos, desc=f"Downloading {os.path.basename(year_dir)}", unit="photo")):
            try:
                # Get download URL
                base_url = photo.get('baseUrl')
                if not base_url:
                    continue
                
                # Add download parameters
                download_url = f"{base_url}=d"
                
                # Generate filename
                creation_time = photo.get('mediaMetadata', {}).get('creationTime', '')
                filename = photo.get('filename', f'photo_{i}')
                
                if creation_time:
                    try:
                        dt = datetime.fromisoformat(creation_time.replace('Z', '+00:00'))
                        timestamp = dt.strftime('%Y%m%d_%H%M%S')
                        filename = f"{timestamp}_{filename}"
                    except ValueError:
                        pass
                
                # Ensure unique filename
                file_path = os.path.join(year_dir, filename)
                counter = 1
                while os.path.exists(file_path):
                    name, ext = os.path.splitext(filename)
                    file_path = os.path.join(year_dir, f"{name}_{counter}{ext}")
                    counter += 1
                
                # Download the photo
                headers = {'Authorization': f'Bearer {access_token}'}
                response = requests.get(download_url, headers=headers, stream=True)
                response.raise_for_status()
                
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                
                downloaded_count += 1
                
                # Rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                print(f"\n   ⚠️  Error downloading photo {i}: {e}")
                continue
        
        return downloaded_count

def main():
    print("🚀 Google Photos Simple Backup Tool")
    print("=" * 50)
    
    # Initialize backup tool
    backup_tool = SimpleGooglePhotosBackup()
    
    # Authenticate
    access_token = backup_tool.authenticate()
    if not access_token:
        print("❌ Authentication failed. Exiting.")
        return
    
    # Get backup directory
    backup_dir = input("\n📁 Enter backup directory path (or press Enter for './google_photos_backup'): ").strip()
    if not backup_dir:
        backup_dir = './google_photos_backup'
    
    # Create backup directory
    os.makedirs(backup_dir, exist_ok=True)
    print(f"📁 Backup directory: {os.path.abspath(backup_dir)}")
    
    # Get all photos
    photos = backup_tool.get_all_photos(access_token)
    if not photos:
        print("❌ No photos found. Exiting.")
        return
    
    # Organize by year
    photos_by_year = backup_tool.organize_photos_by_year(photos)
    if not photos_by_year:
        print("❌ Failed to organize photos. Exiting.")
        return
    
    # Confirm backup
    total_photos = sum(len(photos) for photos in photos_by_year.values())
    print(f"\n📊 Summary:")
    print(f"   Total photos: {total_photos}")
    print(f"   Years: {len(photos_by_year)}")
    print(f"   Backup location: {os.path.abspath(backup_dir)}")
    
    confirm = input(f"\n❓ Proceed with backup? (y/N): ").strip().lower()
    if confirm not in ['y', 'yes']:
        print("❌ Backup cancelled.")
        return
    
    # Start backup
    start_time = time.time()
    total_downloaded = backup_tool.download_photos(access_token, photos_by_year, backup_dir)
    end_time = time.time()
    
    # Final summary
    duration = end_time - start_time
    print(f"\n🎯 Backup Summary:")
    print(f"   Photos downloaded: {total_downloaded}")
    print(f"   Time taken: {duration:.1f} seconds")
    print(f"   Backup location: {os.path.abspath(backup_dir)}")
    print(f"\n✅ Backup completed successfully!")

if __name__ == '__main__':
    main()
