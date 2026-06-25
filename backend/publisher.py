import time
import json
import os
import pandas as pd
import paho.mqtt.client as mqtt

# MQTT Configuration Details
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "motor/data"


def get_csv_filename():
    # This checks which file name actually exists in your folder
    if os.path.exists("SMOOTHED_MOTOR_DATA.csv"):
        return "SMOOTHED_MOTOR_DATA.csv"
    elif os.path.exists("SMOOTHED_MOTOR_DATA (6).csv"):
        return "SMOOTHED_MOTOR_DATA (6).csv"
    else:
        # Look for files matching the start of the name just in case
        for file in os.listdir("."):
            if file.startswith("SMOOTHED_MOTOR_DATA") and file.endswith(".csv"):
                return file
    return None


def publish_motor_telemetry():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)

    print(f"Connecting to broker: {MQTT_BROKER}...")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()

    # Automatically detect the file name
    csv_file = get_csv_filename()

    if not csv_file:
        print("\n[!] ERROR: Could not find any file starting with 'SMOOTHED_MOTOR_DATA' in this folder.")
        print("Please verify that the file is saved inside this exact backend folder.")
        client.loop_stop()
        client.disconnect()
        return

    try:
        print(f"Target found! Loading data from: '{csv_file}'...")
        df = pd.read_csv(csv_file)
        print(f"Successfully loaded {len(df)} rows of motor data. Commencing live stream...")

        for index, row in df.iterrows():
            data_payload = row.to_dict()
            json_payload = json.dumps(data_payload)

            client.publish(MQTT_TOPIC, json_payload)
            print(f"Row {index} Streamed: {json_payload}")

            # --- CHANGED HERE: Changed from 0.1 to 1 for a 1-second delay ---
            time.sleep(1)

        print("Completed streaming telemetry log.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    publish_motor_telemetry()