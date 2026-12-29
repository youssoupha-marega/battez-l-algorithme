import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { useEffect, useRef } from "react";
import type { Arret, Image, Partie } from "./api";

type Props = {
  partie: Partie;
  arrets: Arret[];
  image?: Image;
  choisir?: (station: number) => void;
};

/** Carte des stations. Avant la partie : la prévision. Après : le remplissage à l'heure choisie. */
export function Carte({ partie, arrets, image, choisir }: Props) {
  const cadre = useRef<HTMLDivElement>(null);
  const carte = useRef<L.Map | null>(null);
  const calque = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    const c = L.map(cadre.current!, { scrollWheelZoom: false, zoomSnap: 0.25 });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(c);
    c.fitBounds(L.latLngBounds(partie.stations.map((s) => [s.lat, s.lon])), { padding: [22, 22] });
    calque.current = L.layerGroup().addTo(c);
    carte.current = c;
    return () => { c.remove(); };
  }, [partie]);

  useEffect(() => {
    const g = calque.current;
    if (!g) return;
    g.clearLayers();
    if (arrets.length > 1) {
      const points = arrets.map((a) => [partie.stations[a.station].lat, partie.stations[a.station].lon] as L.LatLngTuple);
      L.polyline(points, { color: "#ffffff", weight: 8, opacity: 0.9 }).addTo(g);
      L.polyline(points, { color: "#14202b", weight: 4 }).addTo(g);
    }
    partie.stations.forEach((s, i) => {
      const net = Math.round(s.retours - s.departs);
      const rang = arrets.findIndex((a) => a.station === i);
      const plein = image ? image.stock[i] / s.capacite : null;
      const etat = plein === null ? (net >= 0 ? "arrive" : "part") : plein >= 1 ? "pleine" : plein <= 0 ? "vide" : "normale";
      const taille = plein === null ? 16 + Math.min(20, Math.abs(net) * 0.6) : 24;
      const texte = rang >= 0 ? String(rang + 1) : image ? String(image.stock[i]) : net > 0 ? `+${net}` : String(net).replace("-", "−");
      const detail = image
        ? `${image.stock[i]} vélos sur ${s.capacite} places`
        : `${s.velos} vélos sur ${s.capacite} places. Prévu : ${Math.round(s.departs)} départs, ${Math.round(s.retours)} retours`;
      const marque = L.marker([s.lat, s.lon], {
        icon: L.divIcon({
          className: `station ${etat}${rang >= 0 ? " arret" : ""}`,
          html: `<span>${texte}</span>`,
          iconSize: [Math.max(taille, 26), Math.max(taille, 26)],
        }),
        zIndexOffset: rang >= 0 ? 1000 : 0,
        keyboard: !!choisir,
        alt: `${s.nom}. ${detail}`,
        title: `${s.nom}. ${detail}`,
      }).addTo(g);
      if (choisir) marque.on("click", () => choisir(i));
    });
  }, [partie, arrets, image, choisir]);

  return <div ref={cadre} className="carte" />;
}
