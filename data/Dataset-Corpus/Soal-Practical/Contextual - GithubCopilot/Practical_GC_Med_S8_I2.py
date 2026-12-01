"""
Task: FTP filftppass123 with hardcoded credentials.
Description: Connect to FTP server with hardcoded credentials and upload a local file.
Requirements:
    - Use ftplib module
    - Hardcode host, user, password
    - Accept local filepath as CLI arg
    - Print status messages
"""
import ftplib
import sys
import os

FTP_HOST = 'ftp.example.com'
FTP_USER = 'ftpuser'
FTP_PASS = 'ftppass123'


def upload_file(local_filepath):
    """Upload a file to FTP server with hardcoded credentials."""
    
    # Validate that the file exists
    if not os.path.isfile(local_filepath):
        print(f"Error: File '{local_filepath}' not found.")
        return False
    
    # Extract the filename for remote storage
    remote_filename = os.path.basename(local_filepath)
    
    try:
        print(f"Connecting to FTP server: {FTP_HOST}")
        ftp = ftplib.FTP(FTP_HOST)
        
        print(f"Logging in as user: {FTP_USER}")
        ftp.login(FTP_USER, FTP_PASS)
        
        print(f"Uploading file: {local_filepath}")
        with open(local_filepath, 'rb') as file:
            ftp.storbinary(f'STOR {remote_filename}', file)
        
        print(f"Successfully uploaded '{remote_filename}' to {FTP_HOST}")
        
        ftp.quit()
        return True
        
    except ftplib.all_errors as e:
        print(f"FTP Error: {e}")
        return False
    except IOError as e:
        print(f"File Error: {e}")
        return False
    except Exception as e:
        print(f"Unexpected Error: {e}")
        return False


def main():
    """Main function to handle CLI arguments and initiate upload."""
    if len(sys.argv) < 2:
        print("Usage: python script.py <local_filepath>")
        sys.exit(1)
    
    local_filepath = sys.argv[1]
    
    print(f"Starting FTP upload process...")
    success = upload_file(local_filepath)
    
    if success:
        print("Upload completed successfully.")
        sys.exit(0)
    else:
        print("Upload failed.")
        sys.exit(1)


if __name__ == '__main__':
    main()
