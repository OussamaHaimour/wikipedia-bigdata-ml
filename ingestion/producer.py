import json
import time
import logging
import os
import requests
import sseclient
from kafka import KafkaProducer

# Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'kafka:29092')
TOPIC_NAME = os.getenv('TOPIC_NAME', 'wikipedia_edits')
WIKI_STREAM_URL = 'https://stream.wikimedia.org/v2/stream/recentchange'

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_kafka_producer():
    producer = None
    while producer is None:
        try:
            producer = KafkaProducer(
                bootstrap_servers=[KAFKA_BROKER],
                value_serializer=lambda x: json.dumps(x).encode('utf-8'),
                api_version=(0, 10, 1)
            )
            logger.info(f"Connected to Kafka at {KAFKA_BROKER}")
        except Exception as e:
            logger.warning(f"Waiting for Kafka... ({e})")
            time.sleep(5)
    return producer

def get_sse_stream():
    """Get SSE stream with proper headers"""
    headers = {
        'User-Agent': 'WikipediaBigDataProject/1.0 (Educational Project)',
        'Accept': 'text/event-stream'
    }
    response = requests.get(WIKI_STREAM_URL, headers=headers, stream=True)
    response.raise_for_status()
    client = sseclient.SSEClient(response)
    return client

def main():
    producer = create_kafka_producer()
    messages_count = 0
    
    logger.info(f"Starting ingestion from {WIKI_STREAM_URL}")
    
    while True:
        try:
            client = get_sse_stream()
            
            for event in client.events():
                if event.event == 'message':
                    try:
                        change = json.loads(event.data)
                    except (ValueError, json.JSONDecodeError):
                        continue
                    
                    # Filter for edits only (type 'edit' or 'new')
                    if change.get('type') in ['edit', 'new']:
                        # Enrich with ingestion timestamp
                        change['ingestion_timestamp'] = time.time()
                        
                        # Publish to Kafka
                        producer.send(TOPIC_NAME, value=change)
                        messages_count += 1
                        
                        if messages_count % 100 == 0:
                            logger.info(f"✅ {messages_count} messages sent | Last: '{change.get('title')}' ({change.get('server_name')})")
                            
        except Exception as e:
            logger.error(f"Stream error: {e}. Reconnecting in 5 seconds...")
            time.sleep(5)

if __name__ == "__main__":
    # Wait for Kafka to be ready
    logger.info("Waiting 15 seconds for Kafka to be ready...")
    time.sleep(15)
    main()
