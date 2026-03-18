import re

def dms_to_decimal(coord_str: str):
    pattern = r"(\d+)°(\d+)'([\d.]+)\"?([NSEW])"
    matches = re.findall(pattern, coord_str)

    if len(matches) != 2:
        raise ValueError("Erwarte Eingabe wie: 54°05'33.2\"N 12°05'55.2\"E")

    result = []
    for deg, minute, sec, hemi in matches:
        deg = int(deg)
        minute = int(minute)
        sec = float(sec)
        dec = deg + minute / 60 + sec / 3600
        if hemi in ("S", "W"):
            dec = -dec
        result.append(dec)

    return tuple(result)  # (lat, lon)

# jetzt kannst du direkt reinkopieren:
coords = """54°05'33.2"N 12°05'55.2"E"""
lat, lon = dms_to_decimal(coords)
print(lat, lon)  # 54.092555555..., 12.098666666...