import logging

logger = logging.getLogger("uvicorn.error")


def send_shipment_status_notification(shipment_id:int,tracking_number:str,status:str)->None:
    logger.info(
        "Notification imulated | Shipment: %s | Tracking: %s | Status: %s",
        shipment_id,
        tracking_number,
        status
    )