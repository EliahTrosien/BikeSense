import json
from pathlib import Path

def tojs(index_list, out_path=None, varname="pts"):
    if out_path is None:
        out_path = "data.js"
    out_path = Path("mapping") / "src" / out_path

    # Prüfen, ob Datei existiert
    file_exists = out_path.exists()

    # JSON → hübsch formatiert
    data = []
    for el in index_list:
        data.append({"lat": el[0], "lng": el[1], "intensity": el[2]})

    json_str = json.dumps(data, indent=4)

    with open(out_path, "a", encoding="utf-8") as f:
        if not file_exists:
            # Falls Datei neu: Array definieren
            f.write(f"window.{varname} = [];\n")

        # Neue Einträge ans bestehende Array anhängen
        f.write(f"window.{varname}.push(...{json_str});\n")

    print("Appended to JS file", out_path)