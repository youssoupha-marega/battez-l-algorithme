import { useState } from "react";
import { dateLongue, useApi, type Evaluation, type JourEvalue } from "./api";

const un = (v: number) => v.toLocaleString("fr-CA", { maximumFractionDigits: 0 });

/** Un point par matinée : au-dessus de la diagonale, l'algorithme gagne. */
function Nuage({ jours }: { jours: JourEvalue[] }) {
  const [choisi, setChoisi] = useState<JourEvalue | null>(null);
  const [L, H, g, b] = [560, 420, 52, 44];
  const [bas, haut] = [-20, 200];
  const x = (v: number) => g + ((v - bas) / (haut - bas)) * (L - g - 12);
  const y = (v: number) => H - b - ((v - bas) / (haut - bas)) * (H - b - 12);
  return (
    <figure className="nuage">
      <div className="lecture" aria-live="polite">
        {choisi
          ? <><strong>{dateLongue(choisi.jour)}</strong> : algorithme {choisi.algo_a}, règle simple {choisi.simple}</>
          : "Touchez un point pour lire la matinée."}
      </div>
      <svg viewBox={`0 0 ${L} ${H}`} role="img" aria-label="Échecs évités chaque matin par l'algorithme et par la règle simple">
        {[0, 50, 100, 150, 200].map((v) => (
          <g key={v}>
            <line x1={g} x2={L - 12} y1={y(v)} y2={y(v)} className="grille" />
            <text x={g - 8} y={y(v) + 4} textAnchor="end">{v}</text>
            <text x={x(v)} y={H - b + 18} textAnchor="middle">{v}</text>
          </g>
        ))}
        <line x1={x(bas)} y1={y(bas)} x2={x(haut)} y2={y(haut)} className="diagonale" />
        <text x={x(60)} y={y(178)}>L'algorithme gagne</text>
        <text x={x(128)} y={y(40)}>La règle simple gagne</text>
        {jours.map((j) => (
          <g key={j.jour} onPointerEnter={() => setChoisi(j)} onPointerDown={() => setChoisi(j)}>
            <circle cx={x(j.simple)} cy={y(j.algo_a)} r={12} fill="transparent" />
            <circle cx={x(j.simple)} cy={y(j.algo_a)} r={choisi === j ? 7 : 5} className={j.algo_a > j.simple ? "gagne" : "perd"} />
          </g>
        ))}
        <text x={(L + g) / 2} y={H - 6} textAnchor="middle">Échecs évités par la règle simple</text>
        <text transform={`translate(12 ${(H - b) / 2}) rotate(-90)`} textAnchor="middle">Échecs évités par l'algorithme</text>
      </svg>
    </figure>
  );
}

export function Preuves() {
  const { donnees: e, erreur } = useApi<Evaluation>("/api/evaluation");
  if (erreur) return <p className="avis">Les résultats ne répondent pas.</p>;
  if (!e) return <p className="avis">Lecture des résultats…</p>;
  const c = e.algo_a_contre_simple;
  const base = e.echecs_par_jour["50 %"];
  const defaites = e.evites_par_jour.filter((j) => j.algo_a <= j.simple);
  return (
    <>
      <header className="entete">
        <h1>L'algorithme est‑il vraiment bon ?</h1>
        <p>Dans notre simulation, il a été jugé sur les vrais trajets de {e.jours} matinées qu'il n'avait jamais vues, de juillet à
          octobre 2026. Son adversaire, la règle simple, va du plus gros surplus vers un gros manque proche.</p>
      </header>
      <div className="chiffres">
        <div><b>{un(base.rien - base.algo_a)}</b><span>échecs évités par matin par l'algorithme, sur {un(base.rien)}</span></div>
        <div><b>{un(base.rien - base.simple)}</b><span>échecs évités par matin par la règle simple</span></div>
        <div><b>{c.jours_gagnes} sur {c.jours}</b><span>matinées gagnées par l'algorithme</span></div>
      </div>
      <p className="note">Chiffres arrondis.</p>
      <p>
        <strong>À savoir :</strong> la règle simple est un adversaire faible. Une règle plus forte a été essayée après le test, sur
        mai et juin seulement. L'avantage de l'algorithme y tombe de 123 % à 41 %. <a href="/guide/resultats/">Voir le contrôle</a>
      </p>
      <section>
        <h2>Chaque matinée, défaites comprises</h2>
        <Nuage jours={e.evites_par_jour} />
        <p>
          <strong>Ses {defaites.length} défaites :</strong>{" "}
          {defaites.map((d) => `${dateLongue(d.jour)} (${d.algo_a} contre ${d.simple})`).join(", ")}.
        </p>
        <details>
          <summary>Voir toutes les matinées</summary>
          <div className="defile">
            <table>
              <thead><tr><th>Matinée</th><th>Règle simple</th><th>Algorithme</th></tr></thead>
              <tbody>{e.evites_par_jour.map((j) => <tr key={j.jour}><th scope="row">{dateLongue(j.jour)}</th><td>{j.simple}</td><td>{j.algo_a}</td></tr>)}</tbody>
            </table>
          </div>
        </details>
      </section>
      <section>
        <h2>Et si les stations n'étaient pas à moitié pleines ?</h2>
        <p>Le vrai stock de 6 h est inconnu. Les tournées ont donc été rejouées avec d'autres stocks, sans prévenir l'algorithme.</p>
        <div className="defile">
          <table>
            <thead><tr><th>Stock à 6 h</th><th>Échecs sans camion</th><th>Règle simple</th><th>Algorithme</th></tr></thead>
            <tbody>
              {Object.entries(e.echecs_par_jour).map(([nom, v]) => (
                <tr key={nom}><th scope="row">{nom === "au hasard" ? "Au hasard, 20 à 80 %" : nom}</th><td>{un(v.rien)}</td><td>{un(v.simple)}</td><td>{un(v.algo_a)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <section>
        <h2>Ce que ces chiffres ne disent pas</h2>
        <ul>
          <li>Ce n'est pas une comparaison avec BIXI Montréal : ses vrais camions sont invisibles dans les données.</li>
          <li>Les personnes reparties sans vélo n'ont laissé aucun trajet. La demande réelle est donc plus forte.</li>
          <li>Les capacités des stations datent de décembre 2026.</li>
        </ul>
        <p><a href="/guide/protocole/">Lire la règle de décision</a> · <a href="/guide/resultats/">Tous les résultats</a></p>
      </section>
    </>
  );
}
