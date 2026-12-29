import obd
import paho.mqtt.client as mqtt
import time

# MQTT Configuration
MQTT_BROKER = "localhost"  # or your broker IP/hostname
MQTT_PORT = 1883
MQTT_TOPIC_SPEED = "obd/speed"
MQTT_TOPIC_RPM = "obd/rpm"

# Setup MQTT client
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="obd_publisher")
client.connect(MQTT_BROKER, MQTT_PORT, 60)

# Connect to OBD-II interface (auto-detect)
connection = obd.OBD()  # you can also use obd.OBD("/dev/ttyUSB0") on Linux

# Check if connection is successful
if not connection.is_connected():
    print("Failed to connect to OBD-II adapter.")
    exit(1)

# Main loop to read and publish data
try:
    while True:
        # Read vehicle speed
        speed_resp = connection.query(obd.commands.SPEED)
        if speed_resp.is_successful():
            speed = speed_resp.value.to("km/h").magnitude
            client.publish(MQTT_TOPIC_SPEED, str(speed))
            print(f"Speed: {speed} km/h")

        # Read engine RPM
        rpm_resp = connection.query(obd.commands.RPM)
        if rpm_resp.is_successful():
            rpm = rpm_resp.value.magnitude
            client.publish(MQTT_TOPIC_RPM, str(rpm))
            print(f"RPM: {rpm}")

        # Delay between queries
        time.sleep(1)

except KeyboardInterrupt:
    print("Stopping OBD MQTT publisher...")

finally:
    connection.close()
    client.disconnect()
