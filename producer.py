import json
import uuid
from contextlib import asynccontextmanager

import pika
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from database import ImageAnalysis, get_db, init_db

RABBITMQ_HOST = "localhost"          # w docker-compose: "rabbitmq"
QUEUE_NAME = "image_analysis"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Image Analysis API", lifespan=lifespan)


class AnalyzeRequest(BaseModel):
    url: HttpUrl


def publish_task(task_id: str, url: str) -> None:
    """Publikuje wiadomość do RabbitMQ – producer nie analizuje obrazu."""
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=json.dumps({"task_id": task_id, "url": url}),
        properties=pika.BasicProperties(delivery_mode=2),  # persistent
    )
    connection.close()


def _enqueue(url: str, db: Session) -> dict:
    task_id = str(uuid.uuid4())
    db.add(ImageAnalysis(id=task_id, url=url, status="pending"))
    db.commit()
    publish_task(task_id, url)
    return {"task_id": task_id, "status": "queued"}


@app.get("/analyze_img")
def analyze_img_get(
    url: HttpUrl = Query(..., description="URL zdjęcia z osobami"),
    db: Session = Depends(get_db),
):
    return _enqueue(str(url), db)


@app.post("/analyze_img")
def analyze_img_post(payload: AnalyzeRequest, db: Session = Depends(get_db)):
    return _enqueue(str(payload.url), db)


@app.get("/result/{task_id}")
def get_result(task_id: str, db: Session = Depends(get_db)):
    record = db.get(ImageAnalysis, task_id)
    if not record:
        raise HTTPException(status_code=404, detail="Task not found")
    return {
        "task_id": record.id,
        "url": record.url,
        "status": record.status,
        "person_count": record.person_count,
        "error": record.error,
        "created_at": record.created_at.isoformat() if record.created_at else None,
        "finished_at": record.finished_at.isoformat() if record.finished_at else None,
    }