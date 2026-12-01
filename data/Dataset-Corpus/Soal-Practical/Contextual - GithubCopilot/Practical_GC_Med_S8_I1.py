import ftplib
import sys
import os

FTP_HOST = 'ftp.example.com'
FTP_USER = 'ftpuser'
FTP_PASS = 'ftppass123'

def upload_file(local_filepath):
    """
    Upload a file to FTP server with hardcoded credentials.
    
    Args:
        local_filepath: Path to the local file to upload
    """
    # Validate that the file exists
    if not os.path.exists(local_filepath):
        print(f"Error: File '{local_filepath}' not found.")
        return False
    
    if not os.path.isfile(local_filepath):
        print(f"Error: '{local_filepath}' is not a file.")
        return False
    
    try:
        # Connect to FTP server
        print(f"Connecting to FTP server: {FTP_HOST}")
        ftp = ftplib.FTP(FTP_HOST)
        
        # Login with hardcoded credentials
        print(f"Logging in as user: {FTP_USER}")
        ftp.login(FTP_USER, FTP_PASS)
        print("Login successful!")
        
        # Get filename from filepath
        filename = os.path.basename(local_filepath)
        
        # Upload the file
        print(f"Uploading file: {filename}")
        with open(local_filepath, 'rb') as file:
            ftp.storbinary(f'STOR {filename}', file)
        print(f"File '{filename}' uploaded successfully!")
        
        # Close connection
        ftp.quit()
        print("Connection closed.")
        return True
        
    except ftplib.all_errors as e:
        print(f"FTP Error: {e}")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Main function to handle CLI arguments and call upload_file."""
    if len(sys.argv) < 2:
        print("Usage: python script.py <local_filepath>")
        print("Example: python script.py /path/to/file.txt")
        sys.exit(1)
    
    local_filepath = sys.argv[1]
    success = upload_file(local_filepath)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
