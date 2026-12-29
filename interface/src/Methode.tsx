const ETAPES = [
  ["Regarder les 20 derniers matins", "L'algorithme les prend comme 20 versions possibles de demain."],
  ["Trouver un premier trajet", "Un calcul exact choisit combien de vélos charger et déposer pour un ordre d'arrêts donné."],
  ["Essayer 6 000 petites modifications", "Changer une station, l'ordre ou quelques vélos. Il garde ce qui n'augmente pas les échecs sur les 20 matins."],
  ["Rejouer la vraie matinée", "La tournée est fixée. Les vrais trajets passent ensuite, un par un."],
];

export function Methode() {
  return (
    <>
      <header className="entete">
        <h1>Comment ça marche ?</h1>
        <p>L'algorithme ne connaît que le passé, comme vous. Il fait beaucoup plus d'essais.</p>
      </header>
      <ol className="etapes">{ETAPES.map(([t, d]) => <li key={t}><h2>{t}</h2><p>{d}</p></li>)}</ol>
      <section>
        <h2>Une idée qui n'a pas aidé</h2>
        <p>
          J'ai ajouté la météo prévue et des arbres de décision. Le gain était de 2 %, trop petit pour être sûr. J'ai gardé la
          version simple.
        </p>
      </section>
      <section>
        <h2>Pour aller plus loin</h2>
        <div className="liens">
          <a href="/guide/"><strong>La documentation</strong><span>Données, protocole, résultats et limites</span></a>
          <a href="/api/docs"><strong>L'API</strong><span>Jouer une tournée depuis votre propre code</span></a>
          <a href="https://github.com/youssoupha-marega/battez-l-algorithme"><strong>Le code</strong><span>Python, FastAPI, React et TypeScript</span></a>
        </div>
      </section>
      <section>
        <h2>Sources</h2>
        <p>
          Trajets et stations : <a href="https://bixi.com/fr/donnees-ouvertes/">BIXI Montréal, données ouvertes</a>,{" "}
          <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">CC BY 4.0</a>. Les trajets ont été réduits à 40 stations, de 6 h à 10 h.
          Météo de l'essai non retenu : <a href="https://open-meteo.com">Open-Meteo</a>, CC BY 4.0.
          Carte : <a href="https://www.openstreetmap.org/copyright">contributeurs d'OpenStreetMap</a>.
        </p>
      </section>
    </>
  );
}
