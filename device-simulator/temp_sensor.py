
import json
import os
import random
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

from awscrt import mqtt
from awsiot import mqtt_connection_builder


BASE_DIR = Path(__file__).parent
CERT_DIR = BASE_DIR / "certs"

ENDPOINT = os.environ["AWS_IOT_ENDPOINT"]
THING_NAME = "IBMS-TEMP-001"
DEVICE_ID = "TEMP-001"

CERT_FILE = CERT_DIR / "device-certificate.pem"
KEY_FILE = CERT_DIR / "device-private.pem.key"
CA_FILE = CERT_DIR / "AmazonRootCA1.pem"

TOPIC = f"ibms/devices/{DEVICE_ID}/telemetry"


def generate_telemetry():
    return {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "device_type": "temperature_sensor",
        "temperature": round(random.uniform(22, 32), 2),
        "humidity": round(random.uniform(40, 75), 2),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def main():

    connection = mqtt_connection_builder.mtls_from_path(
        endpoint=ENDPOINT,
        cert_filepath=str(CERT_FILE),
        pri_key_filepath=str(KEY_FILE),
        ca_filepath=str(CA_FILE),
        client_id=THING_NAME,
        clean_session=False,
        keep_alive_secs=30
    )

    print("Connecting to AWS IoT Core...")

    connection.connect().result(timeout=15)

    print("Connected successfully!")

    try:
        while True:
            telemetry = generate_telemetry()

            payload = json.dumps(telemetry)

            connection.publish(
                topic=TOPIC,
                payload=payload,
                qos=mqtt.QoS.AT_LEAST_ONCE
            )

            print(f"Published: {payload}")

            time.sleep(5)

    except KeyboardInterrupt:
        print("Stopping simulator...")

    finally:
        connection.disconnect().result(timeout=10)
        print("Disconnected from AWS IoT Core.")


if __name__ == "__main__":
    main()
