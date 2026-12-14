import json
import os
from datetime import datetime

import cv2
import numpy as np
import pika
import requests
from ultralytics import YOLO

from database import ImageAnalysis, SessionLocal, init_db

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
QUEUE_NAME = "image_analysis"

model = YOLO("yolov8n.pt")          # lekki model, klasa 0 = person


def analyze_image(url: str) -> int:
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    img = cv2.imdecode(np.frombuffer(resp.content, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Nie udało się zdekodować obrazu")
    results = model(img, classes=[0])
    return len(results[0].boxes)


def process_message(ch, method, properties, body):
    data = json.loads(body)
    task_id, url = data["task_id"], data["url"]
    db = SessionLocal()
    try:
        record = db.get(ImageAnalysis, task_id)
        if not record:
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        record.status = "processing"
        db.commit()

        count = analyze_image(url)

        record.person_count = count
        record.status = "done"
        record.finished_at = datetime.utcnow()
        db.commit()
        print(f"[consumer] {task_id}: {count} osób")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        db.rollback()
        record = db.get(ImageAnalysis, task_id)
        if record:
            record.status = "failed"
            record.error = str(e)
            record.finished_at = datetime.utcnow()
            db.commit()
        print(f"[consumer] Błąd {task_id}: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    finally:
        db.close()


def main():
    init_db()
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_qos(prefetch_count=1)      # jeden task naraz na consumer
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=process_message)
    print("[consumer] Czekam na wiadomości...")
    channel.start_consuming()


if __name__ == "__main__":
    main()