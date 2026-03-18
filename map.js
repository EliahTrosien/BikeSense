// Map wie gewohnt
const map = L.map('map', {
    zoomSnap: 0.5, // erlaubt Viertelschritte (z. B. 12.25, 12.5, …)
    zoomDelta: 0.5, // Mausrad verändert Zoom um 0.25 statt 1
    minZoom: 10,
    maxZoom: 18
}).setView([54.04, 12.07], 12.2);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap'
}).addTo(map);

// Farbzuordnung nach intensity
function getColor(idx) {
    if (idx >= 7.8) return "maroon";
    else if (idx >= 7) return "red";
    else if (idx >= 3) return "orange";
    else if (idx >= 2) return "yellow";
    else if (idx >= 0.7) return "lime";
    else if (idx >= 0) return "green";
    else return "grey"; // fallback
}

// Punkte direkt aus eingebundener JS-Datei
window.pts.forEach(entry => {
    L.circleMarker([entry.lat, entry.lng], {
        radius: 5,
        fillColor: getColor(entry.intensity),
        color: getColor(entry.intensity),
        weight: 1,
        opacity: 1,
        fillOpacity: 0.9
    }).addTo(map);
});