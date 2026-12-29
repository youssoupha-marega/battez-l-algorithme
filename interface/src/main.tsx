import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Jeu } from "./Jeu";
import { Methode } from "./Methode";
import { Preuves } from "./Preuves";
import "./style.css";

const PAGES = {
  "#/": ["Jouer", Jeu],
  "#/preuves": ["Les preuves", Preuves],
  "#/methode": ["Méthode", Methode],
} as const;

function Application() {
  const [adresse, setAdresse] = useState(window.location.hash);
  useEffect(() => {
    const changer = () => {
      setAdresse(window.location.hash);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", changer);
    return () => window.removeEventListener("hashchange", changer);
  }, []);
  const active = adresse in PAGES ? (adresse as keyof typeof PAGES) : "#/";
  const Page = PAGES[active][1];
  return (
    <>
      <nav>
        <a className="marque" href="#/">
          <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M12 19l8-6" /><circle cx="8" cy="22" r="5" /><circle cx="24" cy="10" r="5" /></svg>
          Battez l'algorithme
        </a>
        <div>
          {Object.entries(PAGES).map(([lien, [nom]]) => (
            <a key={lien} href={lien} aria-current={lien === active ? "page" : undefined}>{nom}</a>
          ))}
        </div>
      </nav>
      <main><Page /></main>
      <footer>
        <p><strong>Projet indépendant, sans lien avec BIXI Montréal. Résultats d'une simulation.</strong></p>
        <p>
          Données : BIXI Montréal (CC BY 4.0). Carte : OpenStreetMap. Réalisé par{" "}
          <a href="https://www.youssouphamarega.com">Youssoupha Marega</a>.
        </p>
      </footer>
    </>
  );
}

createRoot(document.getElementById("racine")!).render(<StrictMode><Application /></StrictMode>);
