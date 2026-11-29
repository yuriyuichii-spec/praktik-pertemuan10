"""
Simulasi perangkat IoT (pengganti ESP32) - Pertemuan 10.
Fungsi:
1. Membaca suhu (simulasi)
2. Mempublikasikan suhu ke topik MQTT setiap 5 detik
3. Subscribe ke topik kontrol LED dan menjalankan perintah ON/OFF
4. Mengirim feedback status LED ke broker

Kompatibel dengan paho-mqtt versi 2.x.
"""

import time
import random
import threading
import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
MQTT_BROKER = "localhost"          # Mosquitto lokal
MQTT_PORT = 1883
MQTT_CLIENT_ID = "PythonDevice-001"

TOPIC_SUHU = "iot/kelas/sensor/suhu"
TOPIC_LED = "iot/kelas/aktuator/led"
TOPIC_STATUS = "iot/kelas/status/led"   # feedback status LED

INTERVAL_PUBLISH = 5               # detik

# ================= STATE GLOBAL =================
led_state = "OFF"                  # status LED saat ini


# ================= CALLBACK MQTT (API versi 2) =================
def on_connect(client, userdata, flags, reason_code, properties):
    if not reason_code.is_failure:
        print("[MQTT] Terhubung ke broker")
        # Subscribe di sini agar otomatis diulang setelah reconnect
        client.subscribe(TOPIC_LED, qos=0)
        print(f"[MQTT] Subscribe ke topik: {TOPIC_LED}")
    else:
        print(f"[MQTT] Gagal terhubung, kode: {reason_code}")


def on_message(client, userdata, msg):
    """Dipanggil setiap ada pesan pada topik yang di-subscribe."""
    global led_state
    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    if msg.topic == TOPIC_LED:
        if payload in ("ON", "1"):
            led_state = "ON"
            print("[AKTUATOR] LED MENYALA")
        elif payload in ("OFF", "0"):
            led_state = "OFF"
            print("[AKTUATOR] LED MATI")
        else:
            print(f"[AKTUATOR] Perintah tidak dikenal: {payload}")
            return

        # Kirim feedback status kembali ke broker
        client.publish(TOPIC_STATUS, led_state, qos=0)
        print(f"[MQTT] Publish status: {TOPIC_STATUS} -> {led_state}")


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print(f"[MQTT] Terputus (kode: {reason_code}). Mencoba reconnect...")


# ================= PEMBACAAN SENSOR =================
def baca_suhu():
    """Simulasi pembacaan suhu DHT22: acak sekitar 27 derajat C."""
    base = 27.0
    noise = random.uniform(-1.5, 1.5)
    return round(base + noise, 2)


# ================= THREAD PUBLISH SENSOR =================
def publish_loop(client):
    """Loop terpisah untuk publish data sensor setiap INTERVAL_PUBLISH detik."""
    while True:
        suhu = baca_suhu()
        if suhu is not None and client.is_connected():
            client.publish(TOPIC_SUHU, str(suhu), qos=0)
            print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} °C")
        time.sleep(INTERVAL_PUBLISH)


# ================= MAIN =================
def main():
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=MQTT_CLIENT_ID,
        protocol=mqtt.MQTTv311,
    )
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    # Reconnect otomatis (jeda 1 sampai 30 detik)
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    # connect_async: kalau broker belum menyala, program tidak crash dan terus mencoba
    client.connect_async(MQTT_BROKER, MQTT_PORT, keepalive=60)

    # Jalankan loop network di background (jangan pakai loop_forever)
    client.loop_start()
    time.sleep(1)

    publisher = threading.Thread(target=publish_loop, args=(client,), daemon=True)
    publisher.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Menghentikan program...")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
