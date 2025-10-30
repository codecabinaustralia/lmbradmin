import ftplib, os
from dotenv import load_dotenv

load_dotenv()
HOST = "syd.storage.bunnycdn.com"
USER = "lmbr"
PASS = "d26c83c7-e641-46de-be0497a10138-1c65-4131"
ZONE = "lmbr"
CDN_URL = "https://lmbr.b-cdn.net"

def upload_file(file_bytes, filename, folder="uploads"):
    ftp = ftplib.FTP()
    ftp.connect(HOST, 21)
    ftp.login(USER, PASS)
    ftp.cwd(folder)
    ftp.storbinary(f"STOR {filename}", file_bytes)
    ftp.quit()
    return f"{CDN_URL}/{folder}/{filename}"