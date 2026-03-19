import struct
import matplotlib.pyplot as plt

# === Parameter ===
filename = "./sensordata/sensordata3.bin"  # deine binäre Logdatei (Endung egal)
accel_range_g = 4             # 2, 4, 8 oder 16 (entspricht deiner MPU-Range)
use_mps2 = True               # True = in m/s² plotten, False = in g

# === Binärformat ===
# Little-endian: ax(int16), ay(int16), az(int16), lat_e7(int32), lon_e7(int32)
REC_FMT = "<hhhii"
REC_SIZE = struct.calcsize(REC_FMT)

# === Datei einlesen (binär) ===
with open(filename, "rb") as f:
    data = f.read()

# Falls am Ende unvollständige Bytes hängen, kürzen (z.B. Strom weg mitten im Write)
if len(data) % REC_SIZE != 0:
    valid_bytes = (len(data) // REC_SIZE) * REC_SIZE
    # Optional: print Warnung
    # print(f"Warnung: {len(data)-valid_bytes} Restbytes ignoriert.")
    data = data[:valid_bytes]

ax_raw, ay_raw, az_raw = [], [], []
# lat/lon werden aktuell nicht geplottet, aber wir lesen sie trotzdem mit ein
# lat_e7_list, lon_e7_list = [], []

for ax_i, ay_i, az_i, lat_e7, lon_e7 in struct.iter_unpack(REC_FMT, data):
    ax_raw.append(ax_i)
    ay_raw.append(ay_i)
    az_raw.append(az_i)
    # lat_e7_list.append(lat_e7)
    # lon_e7_list.append(lon_e7)

# === Skala berechnen und in gewünschte Einheit umrechnen ===
# counts per g (±range_g → 32768 counts Vollbereich ⇒ 32768/range_g counts/g)
lsb_per_g = 32768.0 / accel_range_g
g0 = 9.80665

def to_units(vals):
    vals_g = [v / lsb_per_g for v in vals]
    if use_mps2:
        return [v * g0 for v in vals_g]
    return vals_g

ax = to_units(ax_raw)
ay = to_units(ay_raw)
az = to_units(az_raw)

# === Gemeinsame y-Achse bestimmen ===
all_vals = ax + ay + az
if all_vals:
    ymin, ymax = min(all_vals), max(all_vals)
    pad = 0.05 * (ymax - ymin if ymax > ymin else 1.0)
    ymin, ymax = ymin - pad, ymax + pad
else:
    ymin, ymax = -1, 1  # fallback

ylabel = "Beschleunigung (m/s²)" if use_mps2 else "Beschleunigung (g)"

# === Plotten (jede Achse separat, gleiche y-Skalierung) ===
for data_series, name in zip([ax, ay, az], ["ax", "ay", "az"]):
    plt.figure()
    plt.plot(data_series)
    plt.title(name)
    plt.xlabel("Sample")
    plt.ylabel(ylabel)
    plt.ylim(ymin, ymax)
    plt.grid(True)

plt.show()