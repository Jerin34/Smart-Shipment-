import secrets
from datetime import datetime,timezone

def generate_tracking_number() -> str:
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    random_part = secrets.token_hex(5).upper()
    
    return f"SHP--{date_part}-{random_part}"