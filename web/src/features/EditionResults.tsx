import { Link } from "react-router-dom";
import { ClubMark } from "../components/Shared";
import type { PublicData } from "../lib/contracts";
import type { IdentityAsset, SportingEdition } from "../lib/observatory-contract";
import standingsData from "../data/editorial-standings.json";
import cupsData from "../data/editorial-cups.json";
import crestData from "../data/editorial-crests.json";

type Standing = [position: number, name: string, clubId: string | null, points: number, games: number, goalDifference: number];
type Standings = { year: number; source: string; publisher: string; rows: Standing[] };
type Cup = {
  year: number;
  competition: string;
  scheduled?: boolean;
  source: { label: string; url: string };
  rows: { name: string; clubId: string | null; role: string }[];
};
const standings = new Map((standingsData as Standings[]).map(t => [t.year, t]));
const cups = new Map((cupsData as Cup[]).map(c => [`${c.competition}:${c.year}`, c]));
const editorialCrests = crestData as Record<string, IdentityAsset>;

export function hasEditorialResults(edition: SportingEdition) {
  return edition.competition_id === "brasileirao" ? standings.has(edition.year) : cups.has(edition.id);
}

export const editorialCupEditions: SportingEdition[] = Array.from(cups, ([id, c]) => ({
  id,
  year: c.year,
  competition_id: c.competition,
  label: String(c.year),
  status: c.scheduled ? "scheduled" : "finished",
  format: "cup",
  participant_ids: [],
  source_ids: [],
  updated_at: null,
}));

function Team({ data, name, id }: { data: PublicData; name: string; id: string | null }) {
  const club = data["clubs.json"].clubs.find(c => c.id === id);
  return (
    <span className="season-team">
      <ClubMark name={name} crest={club?.crest ?? editorialCrests[name]} />
      {club ? <Link to={`/clubes/${club.id}`}>{name}</Link> : <span>{name}</span>}
    </span>
  );
}

export function EditionResults({ data, edition }: { data: PublicData; edition: SportingEdition }) {
  const table = edition.competition_id === "brasileirao" ? standings.get(edition.year) : undefined;
  const cup = cups.get(edition.id);
  if (table) {
    return (
      <section className="section edition-results" aria-labelledby="edition-results-title">
        <h2 id="edition-results-title">Classificação</h2>
        <table className="season-standings">
          <caption>{table.rows.length} clubes · pontos da competição</caption>
          <thead>
            <tr><th scope="col">Pos.</th><th scope="col">Clube</th><th scope="col"><abbr title="Pontos">Pts</abbr></th><th scope="col"><abbr title="Jogos">J</abbr></th><th scope="col"><abbr title="Saldo de gols">SG</abbr></th></tr>
          </thead>
          <tbody>
            {table.rows.map(([position, name, id, points, games, diff]) => (
              <tr key={position}>
                <td>{position}</td><th scope="row"><Team data={data} name={name} id={id} /></th><td><strong>{points}</strong></td><td>{games}</td><td>{diff > 0 ? `+${diff}` : diff}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <a className="text-link" href={table.source}>Fonte: {table.publisher}</a>
      </section>
    );
  }
  if (cup) {
    return (
      <section className="section edition-results" aria-labelledby="edition-results-title">
        <h2 id="edition-results-title">Final</h2>
        <table className="season-standings">
          <caption>{cup.scheduled ? "Finalistas anunciados pela CBF" : "Campeão e vice da edição"}</caption>
          <thead><tr><th scope="col">Resultado</th><th scope="col">Clube</th></tr></thead>
          <tbody>{cup.rows.map(row => (
            <tr key={row.name}><td>{row.role}</td><th scope="row"><Team data={data} name={row.name} id={row.clubId} /></th></tr>
          ))}</tbody>
        </table>
        <a className="text-link" href={cup.source.url}>Fonte: {cup.source.label}</a>
      </section>
    );
  }
  return (
    <section className="section edition-results" aria-labelledby="edition-results-title">
      <h2 id="edition-results-title">Resultados</h2>
      <p className="section-note">A tabela completa ainda não está disponível nesta edição.</p>
    </section>
  );
}
