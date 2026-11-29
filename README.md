# Praktik Pertemuan 10 - Kontrol Jarak Jauh (Mosquitto, Python, Node-RED Dashboard)

**Nama:** Almas Yuri Aprilian
**NPM:** 2410020106
**Prodi:** Sistem Informasi
**Mata Kuliah:** Pemrograman Internet of Things

## Deskripsi
Sistem monitoring dan kontrol IoT dengan tiga bagian yang terhubung lewat MQTT:
- **Perangkat:** program Python (pengganti ESP32) yang mengirim suhu dan menjalankan perintah LED.
- **Broker:** Mosquitto (`localhost:1883`).
- **Dashboard:** Node-RED Dashboard berisi gauge suhu, switch LED, dan teks status LED.

## Topik MQTT
| Topik | Arah | Isi |
|---|---|---|
| `iot/kelas/sensor/suhu` | Python -> Node-RED | Suhu simulasi, dikirim tiap 5 detik |
| `iot/kelas/aktuator/led` | Node-RED -> Python | `ON` / `OFF` |
| `iot/kelas/status/led` | Python -> Node-RED | Feedback status LED |

## Isi Repository
| File | Fungsi |
|---|---|
| `iot_device.py` | Program Python pengganti ESP32 (paho-mqtt 2.x) |
| `flow-pertemuan10.json` | Ekspor flow Node-RED (mqtt in/out, ui_gauge, ui_switch, ui_text) |
| `screenshots/` | Bukti pengujian |

## Fitur Program Python
- Mengirim suhu simulasi setiap 5 detik.
- Menerima perintah `ON`/`OFF`, menampilkan status LED, dan mengirim feedback status.
- Perintah tidak valid ditolak tanpa mengubah status LED.
- Reconnect otomatis jika broker terputus, dan subscribe ulang di dalam `on_connect`.

## Cara Menjalankan
1. Pastikan Mosquitto berjalan di `localhost:1883`.
2. Pasang dependensi: `pip install paho-mqtt`
3. Jalankan Node-RED (`node-red`), pasang node `node-red-dashboard` lewat Manage palette, lalu Import `flow-pertemuan10.json` dan Deploy.
4. Jalankan perangkat: `python iot_device.py`
5. Buka dashboard: `http://localhost:1880/ui`

## Pengujian
**Lapisan 1 - Mosquitto**
```
mosquitto_sub -h localhost -t "iot/kelas/#" -v
mosquitto_pub -h localhost -t "iot/kelas/sensor/suhu" -m "26.5"
```

**Lapisan 2 - Program Python**
```
mosquitto_pub -h localhost -t "iot/kelas/aktuator/led" -m "ON"
mosquitto_pub -h localhost -t "iot/kelas/aktuator/led" -m "OFF"
```
Python menampilkan `LED MENYALA` / `LED MATI` dan mengirim status ke `iot/kelas/status/led`.

**Lapisan 3 - Dashboard**
- Gauge suhu berubah tiap 5 detik.
- Switch LED mengirim `ON`/`OFF` ke Python, dan teks Status LED mengikuti feedback.

**Uji ketahanan**
1. Restart program Python: dashboard berhenti sejenak lalu pulih.
2. Restart Mosquitto (`net stop mosquitto` lalu `net start mosquitto`): Python menyambung ulang otomatis.
3. Perintah tidak valid (`BLAH`): ditolak, status LED tidak berubah.
