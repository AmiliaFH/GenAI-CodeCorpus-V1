import ftplib
import sys
import os

FTP_HOST = 'ftp.example.com'
FTP_USER = 'ftpuser'
FTP_PASS = 'ftppass123'


def upload_file(local_filepath):
    """
    Connect to FTP server and upload a local file.
    
    Args:
        local_filepath: Path to the local file to upload
    """
    # Validate that the local file exists
    if not os.path.exists(local_filepath):
        print(f"Error: File '{local_filepath}' does not exist.")
        return False
    
    if not os.path.isfile(local_filepath):
        print(f"Error: '{local_filepath}' is not a file.")
        return False
    
    # Get filename from the path
    filename = os.path.basename(local_filepath)
    
    try:
        # Connect to FTP server
        print(f"Connecting to {FTP_HOST}...")
        ftp = ftplib.FTP(FTP_HOST, FTP_USER, FTP_PASS)
        print(f"Connected successfully to {FTP_HOST}")
        
        # Print welcome message
        print(f"Server response: {ftp.getwelcome()}")
        
        # Upload the file
        print(f"Uploading file '{filename}'...")
        with open(local_filepath, 'rb') as f:
            ftp.storbinary(f'STOR {filename}', f)
        print(f"File '{filename}' uploaded successfully.")
        
        # Close the connection
        ftp.quit()
        print("Connection closed.")
        return True
        
    except ftplib.all_errors as e:
        print(f"FTP Error: {e}")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


if __name__ == "__main__":
    # Check if filepath argument is provided
    if len(sys.argv) < 2:
        print("Usage: python Practical_GC_Med_S8_I3.py <local_filepath>")
        sys.exit(1)
    
    local_filepath = sys.argv[1]
    
    # Attempt to upload the file
    success = upload_file(local_filepath)
    sys.exit(0 if success else 1)
