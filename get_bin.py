import struct

REC_FMT = "<hhhii"  # ax, ay, az, lat_e7, lon_e7
REC_SIZE = struct.calcsize(REC_FMT)

with open("sensordata1.bin", "rb") as f:
    data = f.read()

n = len(data) // REC_SIZE
recs = [struct.unpack_from(REC_FMT, data, i*REC_SIZE) for i in range(n)]

# Beispiel: erstes Sample „normalisiert“
ax, ay, az, lat_e7, lon_e7 = recs[0]
lat = lat_e7 / 1e7
lon = lon_e7 / 1e7