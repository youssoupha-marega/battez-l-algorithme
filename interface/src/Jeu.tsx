import { useCallback, useEffect, useRef, useState } from "react";
import { bilan, dateLongue, lire, proposer, useApi, type Arret, type Joueur, type Partie, type Verdict } from "./api";
import { Carte } from "./Carte";

const NOMS: Record<Joueur, string> = { vous: "Vous", algorithme: "Algorithme", simple: "Règle simple", rien: "Ne rien faire" };

function Jauge({ nom, valeur, max, texte }: { nom: string; valeur: number; max: number; texte: string }) {
  return (
    <div className={valeur > max ? "jauge trop" : "jauge"}>
      <span>{nom}</span><strong>{texte}</strong>
      <div><i style={{ width: `${Math.min(100, (valeur / max) * 100)}%` }} /></div>
    </div>
  );
}

function Preparation({ partie, jouer }: { partie: Partie; jouer: (a: Arret[]) => Promise<void> }) {
  const [arrets, setArrets] = useState<Arret[]>([]);
  const [message, setMessage] = useState("");
  const [attente, setAttente] = useState(false);
  const { secondes, charge, erreur } = bilan(arrets, partie);

  const choisir = useCallback((station: number) => {
    setMessage("");
    setArrets((liste) => {
      if (liste.some((a) => a.station === station)) return liste.filter((a) => a.station !== station);
      if (liste.length >= partie.regles.arrets) return liste;
      return [...liste, { station, velos: proposer(station, liste, partie) }];
    });
  }, [partie]);

  const changer = (i: number, pas: number) =>
    setArrets(arrets.map((a, k) => (k === i ? { ...a, velos: Math.max(-30, Math.min(30, a.velos + pas)) } : a)));

  async function lancer() {
    setAttente(true);
    try {
      await jouer(arrets.filter((a) => a.velos));
    } catch (e) {
      setMessage((e as Error).message);
      setAttente(false);
    }
  }

  return (
    <div className="plateau">
      <div>
        <Carte partie={partie} arrets={arrets} choisir={choisir} />
        <p className="legende">
          <span><i className="pastille arrive" />Se remplit le matin : prenez des vélos</span>
          <span><i className="pastille part" />Se vide le matin : déposez des vélos</span>
        </p>
        <p className="note">Le nombre est le gain ou la perte de vélos prévu entre 6 h et 10 h, selon les 20 derniers matins ouvrés. Zoomez au centre-ville pour séparer les stations.</p>
      </div>
      <div className="panneau">
        <h2>Votre tournée</h2>
        <Jauge nom="Temps" valeur={secondes} max={partie.regles.temps_s} texte={`${Math.round(secondes / 60)} min sur 120`} />
        <Jauge nom="Dans le camion" valeur={charge} max={partie.regles.camion} texte={`${charge} vélos sur 30`} />
        {arrets.length === 0 && (
          <p>Touchez une station <b className="mot arrive">orange</b> pour charger des vélos, puis une <b className="mot part">bleue</b> pour les déposer.</p>
        )}
        <ol className="arrets">
          {arrets.map((a, i) => {
            const s = partie.stations[a.station];
            return (
              <li key={a.station}>
                <div>
                  <strong>{s.nom}</strong>
                  <span>{a.velos >= 0 ? `Charger ${a.velos}` : `Déposer ${-a.velos}`} · {s.velos} vélos, {s.capacite} places</span>
                </div>
                <div className="pas">
                  <button aria-label={`Moins de vélos chargés à ${s.nom}`} onClick={() => changer(i, -1)}>−</button>
                  <button aria-label={`Plus de vélos chargés à ${s.nom}`} onClick={() => changer(i, 1)}>+</button>
                  <button aria-label={`Retirer ${s.nom}`} onClick={() => choisir(a.station)}>×</button>
                </div>
              </li>
            );
          })}
        </ol>
        <p className="etat" aria-live="polite">{message || (arrets.length ? erreur || `Tournée prête, ${arrets.length} arrêts sur 8 au plus.` : "")}</p>
        <button className="principal" disabled={!arrets.length || !!erreur || attente} onClick={lancer}>
          {attente ? "Rejeu en cours…" : "Rejouer les trajets de ce matin-là"}
        </button>
        {arrets.length > 0 && <button className="discret" onClick={() => setArrets([])}>Recommencer</button>}
      </div>
    </div>
  );
}

export function phrase(v: Verdict): string {
  const ecart = v.vous.evites - v.algorithme.evites;
  if (ecart > 0) return `Vous battez l'algorithme, avec ${ecart} échecs évités de plus.`;
  if (ecart === 0) return "Égalité avec l'algorithme.";
  if (v.vous.evites > v.simple.evites) return "Vous battez la règle simple, mais pas l'algorithme.";
  return "L'algorithme gagne cette matinée.";
}

function Fin({ partie, v, rejouer, suivante }: { partie: Partie; v: Verdict; rejouer: () => void; suivante: () => void }) {
  const [joueur, setJoueur] = useState<Joueur>("vous");
  const [t, setT] = useState(0);
  const [marche, setMarche] = useState(true);
  const titre = useRef<HTMLHeadingElement>(null);
  const derniere = v.vous.images.length - 1;
  useEffect(() => { titre.current?.focus(); }, []);
  useEffect(() => {
    if (!marche) return;
    if (t >= derniere) { setMarche(false); return; }
    const m = setTimeout(() => setT(t + 1), 350);
    return () => clearTimeout(m);
  }, [t, marche, derniere]);

  const minutes = 360 + t * 10;
  const heure = `${Math.floor(minutes / 60)} h ${String(minutes % 60).padStart(2, "0")}`;
  const scores = (["vous", "algorithme", "simple"] as Joueur[]).map((j) => ({ j, n: v[j].evites }));
  const max = Math.max(1, ...scores.map((s) => Math.abs(s.n)));
  return (
    <div className="plateau">
      <div>
        <Carte partie={partie} arrets={v[joueur].arrets} image={v[joueur].images[t]} />
        <div className="lecteur">
          <button onClick={() => { if (t >= derniere) setT(0); setMarche(!marche); }}>{marche ? "Pause" : "Revoir"}</button>
          <input type="range" min={0} max={derniere} value={t} aria-label="Heure" aria-valuetext={heure}
            onChange={(e) => { setMarche(false); setT(+e.target.value); }} />
          <strong>{heure}</strong>
        </div>
        <p className="legende">
          <span><i className="pastille vide" />Vide</span>
          <span><i className="pastille normale" />Vélos et places</span>
          <span><i className="pastille pleine" />Pleine</span>
        </p>
      </div>
      <div className="panneau">
        <h2 ref={titre} tabIndex={-1}>{phrase(v)}</h2>
        <p>Échecs évités par rapport à ne rien faire :</p>
        <div className="scores">
          {scores.map(({ j, n }) => (
            <div key={j} className={j}>
              <span>{NOMS[j]}</span>
              <div><i style={{ width: `${(Math.max(0, n) / max) * 100}%` }} /></div>
              <strong>{n}</strong>
            </div>
          ))}
        </div>
        <p className="note">
          Sans camion, notre rejeu compte {v.rien.echecs} échecs ce matin-là : quelqu'un sans vélo au départ, ou sans place à l'arrivée.
        </p>
        <p>Voir la tournée de :</p>
        <div className="choix" role="group" aria-label="Tournée affichée">
          {(["vous", "algorithme", "simple", "rien"] as Joueur[]).map((j) => (
            <button key={j} aria-pressed={j === joueur} onClick={() => { setJoueur(j); setT(0); setMarche(true); }}>{NOMS[j]}</button>
          ))}
        </div>
        <p className="etat">À {heure} : {v[joueur].images[t].echecs} échecs au total.</p>
        <button className="principal" onClick={rejouer}>Réessayer ce matin</button>
        <button className="discret" onClick={suivante}>Autre matinée</button>
      </div>
    </div>
  );
}

export function Jeu() {
  const liste = useApi<string[]>("/api/parties");
  const [rang, setRang] = useState<number | null>(null);
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const jours = liste.donnees ?? [];
  const jour = jours.length ? jours[(rang ?? Math.floor(jours.length / 2)) % jours.length] : null;
  const { donnees: partie, erreur } = useApi<Partie>(jour && `/api/parties/${jour}`);

  async function jouer(arrets: Arret[]) {
    setVerdict(await lire<Verdict>(`/api/parties/${jour}/jouer`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ arrets }),
    }));
  }
  const aller = (r: number) => { setVerdict(null); setRang(r); };

  return (
    <>
      <header className="entete">
        <h1>Où envoyer le camion de vélos ?</h1>
        <p>
          Le matin, les vélos partagés quittent le Plateau et s'entassent au centre-ville. Vous avez un camion, huit arrêts et
          deux heures avant 6 h. Votre but : éviter plus d'échecs que l'algorithme. Un échec, c'est une personne sans vélo au
          départ ou sans place à l'arrivée.
        </p>
      </header>
      {(liste.erreur || erreur) && <p className="avis">Le jeu ne répond pas. Rechargez la page dans un instant.</p>}
      {!partie && !erreur && !liste.erreur && <p className="avis">Préparation de la carte…</p>}
      {partie && jour && (
        <>
          <label className="matinee">
            Matinée
            <select value={jour} onChange={(e) => aller(jours.indexOf(e.target.value))}>
              {jours.map((j) => <option key={j} value={j}>{dateLongue(j)}</option>)}
            </select>
          </label>
          {verdict ? (
            <Fin partie={partie} v={verdict} rejouer={() => setVerdict(null)} suivante={() => aller((jours.indexOf(jour) + 1) % jours.length)} />
          ) : (
            <Preparation key={partie.jour} partie={partie} jouer={jouer} />
          )}
        </>
      )}
      <p className="note large">
        Simulation : on suppose que chaque station est à moitié pleine à 6 h, car le vrai stock n'est pas publié. Les vrais
        camions de BIXI Montréal n'apparaissent pas dans les données.
      </p>
    </>
  );
}
