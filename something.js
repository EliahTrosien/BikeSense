fetch('sensordata3.txt')
  .then(r => r.text())
  .then(text => {
    let pts = [];

    text.trim().split("\n").forEach(line => {
      let parts = line.split(",").map(s => s.trim());
      if (parts.length < 5) return; // Zeilen ohne alle Spalten überspringen

      // aus deiner Struktur: ax, ay, az, lat_e7, lon_e7
      let ax = parseInt(parts[0], 10);
      let ay = parseInt(parts[1], 10);
      let az = parseInt(parts[2], 10);
      let lat = parseInt(parts[3], 10) / 1e7; // wieder in Grad wandeln
      let lng = parseInt(parts[4], 10) / 1e7;

      // einfache Intensität, z. B. Betrag der Beschleunigung
      let inten = Math.sqrt(ax*ax + ay*ay + az*az);

      // normalisieren kannst du später, erstmal Rohwerte rein
      pts.push([lat, lng, inten]);
    });

    // Heatmap erzeugen
    L.heatLayer(pts, { radius: 15, blur: 5, max: 1 }).addTo(map);

    // optional Karte auf Punkte zoomen
    map.fitBounds(pts.map(p => [p[0], p[1]]));
  })
  .catch(err => console.error("Fehler beim Laden:", err));