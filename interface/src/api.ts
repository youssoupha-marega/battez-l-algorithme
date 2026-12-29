import { useEffect, useState } from "react";

export type Arret = { station: number; velos: number };
export type Regles = { camion: number; arrets: number; temps_s: number; arret_s: number; par_velo_s: number };
export type Station = {
  nom: string; lat: number; lon: number; capacite: number; velos: number; departs: number; retours: number;
};
export type Partie = { jour: string; regles: Regles; stations: Station[]; temps_s: number[][] };
export type Image = { stock: number[]; echecs: number };
export type Resultat = {
  echecs: number; evites: number; duree_s: number; arrets: Arret[];
  sans_velo: number[]; sans_place: number[]; images: Image[];
};
export type Joueur = "vous" | "algorithme" | "simple" | "rien";
export type Verdict = Record<Joueur, Resultat> & { jour: string };
export type JourEvalue = { jour: string; simple: number; algo_a: number; plafond: number };
export type Evaluation = {
  jours: number;
  echecs_par_jour: Record<string, Record<string, number>>;
  algo_a_contre_simple: {
    gain: number; bas: number; haut: number; mois_gagnes: number; mois: number;
    jours_gagnes: number; jours_egaux: number; jours: number;
  };
  evites_par_jour: JourEvalue[];
};

export async function lire<T>(adresse: string, options?: RequestInit): Promise<T> {
  const r = await fetch(adresse, options);
  const corps = await r.json();
  if (!r.ok) throw new Error(typeof corps.detail === "string" ? corps.detail : "Le serveur a refusé la demande.");
  return corps;
}

export function useApi<T>(adresse: string | null) {
  const [etat, setEtat] = useState<{ donnees?: T; erreur?: string }>({});
  useEffect(() => {
    if (!adresse) return;
    let actif = true;
    lire<T>(adresse)
      .then((donnees) => actif && setEtat({ donnees }))
      .catch((e: Error) => actif && setEtat({ erreur: e.message }));
    return () => { actif = false; };
  }, [adresse]);
  return etat;
}

export const dateLongue = (iso: string) =>
  new Date(`${iso}T12:00`).toLocaleDateString("fr-CA", { weekday: "long", day: "numeric", month: "long", year: "numeric" });

/** Durée, chargement et première erreur d'une tournée. Le serveur refait la même vérification. */
export function bilan(arrets: Arret[], p: Partie) {
  const { regles: r, stations, temps_s } = p;
  let secondes = 0, charge = 0;
  let erreur = "";
  arrets.forEach((a, i) => {
    const s = stations[a.station];
    secondes += r.arret_s + r.par_velo_s * Math.abs(a.velos);
    if (i) secondes += temps_s[arrets[i - 1].station][a.station];
    charge += a.velos;
    if (erreur) return;
    if (a.velos > s.velos) erreur = `${s.nom} n'a que ${s.velos} vélos.`;
    else if (-a.velos > s.capacite - s.velos) erreur = `${s.nom} n'a que ${s.capacite - s.velos} places libres.`;
    else if (charge < 0) erreur = `Il manque ${-charge} vélos dans le camion à l'arrêt ${i + 1}.`;
    else if (charge > r.camion) erreur = `Le camion déborde à l'arrêt ${i + 1} : ${charge} vélos.`;
  });
  if (!erreur && secondes > r.temps_s) erreur = "La tournée dépasse deux heures.";
  if (!erreur && charge > 0) erreur = `Il reste ${charge} vélos à déposer.`;
  return { secondes, charge, erreur };
}

/** Propose un nombre de vélos pour un nouvel arrêt. */
export function proposer(station: number, arrets: Arret[], p: Partie): number {
  const s = p.stations[station];
  const { charge } = bilan(arrets, p);
  const net = Math.round(s.retours - s.departs);
  if (net > 0 || charge === 0) return Math.min(s.velos, p.regles.camion - charge, Math.max(net, 1), 15);
  return -Math.min(charge, s.capacite - s.velos, Math.max(-net, 1));
}
