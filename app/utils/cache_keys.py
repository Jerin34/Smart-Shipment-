def public_tracking_cache_key(tracking_number:str) -> str:
    return f"Shipment Tracking : public:{tracking_number.strip().upper()}"
