import { Link } from "react-router-dom";
import type { PublicData } from "../lib/contracts";

export function Home({ data }: { data: PublicData }) {
  const { scope, approved_results } = data.manifest;
  const season = data["observatory.json"].current_season;
  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <div className="eyebrow"><span /> OBSERVATÓRIO DO FUTEBOL BRASILEIRO</div>
          <h1 tabIndex={-1}>A GRANDEZA<br />TEM HISTÓRIA.</h1>
          <p>Consulte temporadas, resultados e fontes do futebol brasileiro.</p>
          <div className="hero-actions">
            <Link className="button primary" to={`/temporada?ano=${season}`}>
              Temporada {season}
            </Link>
            <Link className="button secondary" to="/linha-do-tempo">
              Linha do tempo
            </Link>
          </div>
        </div>
        <div className="hero-art">
          <img src={`${import.meta.env.BASE_URL}assets/pitch.svg`} alt="" />
          <div className="art-years">
            <span>{scope.first_year}</span><i /><span>{season}</span>
          </div>
        </div>
      </section>
      <section className="research-strip" aria-label="Arquivo histórico">
        <div className="strip-metric">
          <strong>{approved_results}</strong><span>títulos homologados</span>
        </div>
        <div className="strip-metric">
          <strong>{scope.last_year}</strong><span>último ano no recorte do ranking</span>
        </div>
        <Link className="text-link" to="/metodologia">Método e critérios</Link>
      </section>
    </>
  );
}
