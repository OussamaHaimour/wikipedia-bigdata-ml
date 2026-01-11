import json
import time
import logging
import os
from kafka import KafkaConsumer
from influxdb import InfluxDBClient

# Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'kafka:29092')
TOPIC_NAME = os.getenv('TOPIC_NAME', 'wikipedia_edits')
INFLUXDB_HOST = os.getenv('INFLUXDB_HOST', 'influxdb')
INFLUXDB_PORT = int(os.getenv('INFLUXDB_PORT', 8086))
INFLUXDB_DB = os.getenv('INFLUXDB_DB', 'wikipedia_metrics')

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from taxonomy import TOPIC_KEYWORDS, extract_topic


def create_influx_client():
    """Create InfluxDB client with retry"""
    client = None
    while client is None:
        try:
            client = InfluxDBClient(host=INFLUXDB_HOST, port=INFLUXDB_PORT)
            client.create_database(INFLUXDB_DB)
            client.switch_database(INFLUXDB_DB)
            logger.info(f"Connected to InfluxDB: {INFLUXDB_DB}")
        except Exception as e:
            logger.warning(f"Waiting for InfluxDB... ({e})")
            time.sleep(5)
            client = None
    return client

def main():
    influx_client = create_influx_client()
    
    consumer = KafkaConsumer(
        TOPIC_NAME,
        bootstrap_servers=[KAFKA_BROKER],
        auto_offset_reset='latest',
        enable_auto_commit=True,
        group_id='speed-layer-group',
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )
    
    logger.info(f"Connected to Kafka topic: {TOPIC_NAME}")
    logger.info(f"Starting Speed Layer with {len(TOPIC_KEYWORDS)} topic categories...")
    
    messages_count = 0
    topic_stats = {}
    
    for message in consumer:
        try:
            data = message.value
            title = data.get('title', '')
            
            # Check Namespace first (Robust Meta detection for all languages)
            # 0=Main, 6=File, 14=Category, etc.
            namespace = data.get('namespace')
            
            if namespace is not None and namespace != 0:
                topic = 'meta'
                subtype = None
            else:
                topic, subtype = extract_topic(title, data.get('comment'))
            
            # Track stats
            topic_stats[topic] = topic_stats.get(topic, 0) + 1
            
            # Write to InfluxDB
            is_bot = data.get('bot', False)
            point = {
                "measurement": "edits",
                "tags": {
                    "topic": topic,
                    "subtype": subtype if subtype else "unknown",
                    "wiki": data.get('server_name', 'unknown'),
                    "type": data.get('type', 'edit'),
                    "user": data.get('user', 'anonymous')[:50],
                    "bot": "true" if is_bot else "false"
                },
                "fields": {
                    "count": 1,
                    "title": title[:200],
                    "size": data.get('length', {}).get('new', 0) - data.get('length', {}).get('old', 0)
                }
            }

            
            influx_client.write_points([point])
            messages_count += 1
            
            if messages_count % 100 == 0:
                # Show top 5 categories
                sorted_topics = sorted(topic_stats.items(), key=lambda x: x[1], reverse=True)[:5]
                top_str = ", ".join([f"{t}:{c}" for t, c in sorted_topics])
                other_pct = (topic_stats.get('other', 0) / messages_count) * 100
                logger.info(f"📊 {messages_count} msgs | Other: {other_pct:.1f}% | Top: {top_str}")
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")

if __name__ == "__main__":
    time.sleep(10)  # Wait for services
    main()
