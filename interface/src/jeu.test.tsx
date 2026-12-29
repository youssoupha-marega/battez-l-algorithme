import { expect, test } from "vitest";
import { bilan, proposer, type Partie, type Verdict } from "./api";
import { phrase } from "./Jeu";

const station = (nom: string, velos: number, departs: number, retours: number) => ({ nom, lat: 45.5, lon: -73.6, capacite: 20, velos, departs, retours });
const partie: Partie = {
  jour: "2026-07-03",
  regles: { camion: 30, arrets: 8, temps_s: 7200, arret_s: 180, par_velo_s: 30 },
  stations: [station("Centre", 10, 5, 40), station("Plateau", 10, 40, 5)],
  temps_s: [[0, 600], [600, 0]],
};

test("durée et erreurs, comme sur le serveur", () => {
  const ok = bilan([{ station: 0, velos: 8 }, { station: 1, velos: -8 }], partie);
  expect(ok).toEqual({ secondes: 2 * 180 + 16 * 30 + 600, charge: 0, erreur: "" });
  expect(bilan([{ station: 0, velos: 8 }], partie).erreur).toBe("Il reste 8 vélos à déposer.");
  expect(bilan([{ station: 0, velos: 11 }], partie).erreur).toBe("Centre n'a que 10 vélos.");
  expect(bilan([{ station: 1, velos: -3 }], partie).erreur).toMatch("Il manque 3 vélos");
});

test("la proposition charge au centre et dépose sur le Plateau", () => {
  expect(proposer(0, [], partie)).toBe(10);
  expect(proposer(1, [{ station: 0, velos: 10 }], partie)).toBe(-10);
});

test("le verdict ne flatte pas", () => {
  const v = (vous: number, algorithme: number, simple: number) =>
    ({ vous: { evites: vous }, algorithme: { evites: algorithme }, simple: { evites: simple } }) as Verdict;
  expect(phrase(v(50, 40, 10))).toBe("Vous battez l'algorithme, avec 10 échecs évités de plus.");
  expect(phrase(v(40, 40, 10))).toBe("Égalité avec l'algorithme.");
  expect(phrase(v(20, 40, 10))).toBe("Vous battez la règle simple, mais pas l'algorithme.");
  expect(phrase(v(5, 40, 10))).toBe("L'algorithme gagne cette matinée.");
});
