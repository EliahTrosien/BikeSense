#!/usr/bin/env python3
# bin2txt.py — konvertiert dein 14-Byte-Binärformat zu einer normalen TXT/CSV

import struct
import csv
import sys
from pathlib import Path

# ====== Einstellungen ======
# Eingabe/ Ausgabe: per Argument oder hier festlegen
#   python bin2txt.py input.bin output.txt
if len(sys.argv) >= 2:
    in_path = Path(sys.argv[1])
else:
    in_path = Path("sensordata/sensordata3.bin")  # <— ggf. anpassen

if len(sys.argv) >= 3:
    out_path = Path(sys.argv[2])
else:
    out_path = in_path.with_suffix(".txt")

WRITE_HEADER = False  # True = erste Zeile: ax, ay, az, lat, lng

# Binär-Record: little-endian int16,int16,int16,int32,int32
REC_FMT = "<hhhii"
REC_SIZE = struct.calcsize(REC_FMT)

# Chunk-Größe (Vielfaches von REC_SIZE für Streaming großer Dateien)
CHUNK_RECS = 8192
CHUNK_BYTES = CHUNK_RECS * REC_SIZE

def main():
    if not in_path.exists():
        print(f"Datei nicht gefunden: {in_path}")
        sys.exit(1)

    total_written = 0

    with in_path.open("rb") as fin, out_path.open("w", newline="") as fout:
        writer = csv.writer(fout, delimiter=",", lineterminator="\n")
        if WRITE_HEADER:
            writer.writerow(["ax", "ay", "az", "lat", "lng"])

        while True:
            blob = fin.read(CHUNK_BYTES)
            if not blob:
                break

            # Falls am Ende unvollständige Bytes hängen (z.B. Stromausfall beim Schreiben)
            rem = len(blob) % REC_SIZE
            if rem:
                # Rest für späteren Read zurücklegen (oder einfach ignorieren, wenn wir am Ende sind)
                fin.seek(-rem, 1)  # 1 = SEEK_CUR
                blob = blob[:-rem]
                if not blob:
                    break

            # Effizientes Unpack über Iterator
            for ax, ay, az, lat_e7, lon_e7 in struct.iter_unpack(REC_FMT, blob):
                # Genau dein altes Textformat ohne Zeit:
                # ax, ay, az, lat, lng   (lat/lng sind bereits *1e7 gespeichert)
                writer.writerow((ax, ay, az, lat_e7, lon_e7))
                total_written += 1

    print(f"Fertig: {total_written} Zeilen nach {out_path}")

if __name__ == "__main__":
    main()