import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
const exportedSeason = JSON.parse(
  readFileSync("public/data/observatory.json", "utf8"),
).current_season;
const convention = JSON.parse(
  readFileSync("public/data/methodology.json", "utf8"),
).flamengo_1987;
import AxeBuilder from "@axe-core/playwright";
test("home e navegação mobile", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("./");
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "GRANDEZA",
  );
  await page.screenshot({
    path: test.info().outputPath("home.png"),
    fullPage: true,
  });
  if (await page.getByRole("button", { name: "Abrir menu" }).isVisible()) {
    await page.getByRole("button", { name: "Abrir menu" }).click();
    const menu = page.getByRole("dialog", { name: "Explore o IGFB" });
    await expect(menu).toBeVisible();
    await menu.getByRole("link", { name: "Clubes", exact: true }).click();
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      "Cada camisa, uma história.",
    );
    await expect(menu).toHaveCount(0);
  }
  expect(errors).toEqual([]);
});
// Cada rota tem seu próprio orçamento de 30 s: a varredura integral de nove
// páginas em um único teste atingia o limite do runner mobile. As verificações
// de overflow, screenshots, erros de página e axe permanecem em todas as rotas.
for (const [route, heading] of [
  ["/temporada", `Temporada ${exportedSeason}`],
  ["/competicoes", "Cada disputa tem seu lugar."],
  ["/ranking", "A posição vem depois da prova."],
  ["/clubes", "Cada camisa, uma história."],
  ["/comparador", "Compare o que sabemos."],
  ["/linha-do-tempo", "Linha do tempo"],
  ["/pesquisa", "Transparência em campo."],
  ["/metodologia", "O método precisa jogar aberto."],
  ["/laboratorio", "Mude o peso. Questione o resultado."],
]) {
  test(`rota ${route}: integridade visual e acessibilidade`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(`./#${route}`);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(heading);
    await page.screenshot({
      path: test.info().outputPath(route.slice(1) + ".png"),
      fullPage: true,
    });
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    ).toBe(true);
    const axe = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
      .analyze();
    expect(axe.violations).toEqual([]);
    expect(errors).toEqual([]);
  });
}
test("clubes, comparação e filtros do almanaque", async ({ page }) => {
  await page.goto("./#/clubes");
  await page.getByRole("textbox", { name: "Buscar clube" }).fill("gremio");
  await page
    .getByRole("link")
    .filter({ has: page.getByRole("heading", { name: "Grêmio", exact: true }) })
    .click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Grêmio");
  await expect(
    page.getByText("Dados ainda não homologados", { exact: true }),
  ).toBeVisible();
  await page.goto("./#/comparador");
  await expect(page.getByRole("table")).toBeVisible();
  await expect(page.getByText("Modo: pesquisa documental")).toBeVisible();
  await page.goto("./#/linha-do-tempo?ano=1987");
  await expect(
    page.getByText(convention, { exact: true }).first(),
  ).toBeVisible();
  await page.getByRole("combobox", { name: "Competição" }).click();
  await page.getByRole("option", { name: "Libertadores", exact: true }).click();
  await expect(page.getByRole("button", { name: /2026/ })).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByRole("link", { name: "Ver resultados da edição" })).toHaveAttribute("href", /libertadores%3A2026/);
});
test("simulação separada, restauração e teclado", async ({ page }) => {
  await page.goto("./#/laboratorio");
  await page.getByRole("button", { name: "Iniciar simulação" }).click();
  const slider = page.getByRole("slider", { name: "Libertadores · Título" });
  await slider.focus();
  await slider.press("Home");
  await expect(slider).toHaveAttribute("aria-valuenow", "0");
  await page
    .getByRole("button", { name: "Guardar cenário nesta sessão" })
    .click();
  await expect(
    page.getByRole("status", { name: "Cenário guardado" }),
  ).toContainText("Cenário guardado");
  await page.getByRole("button", { name: "Restaurar pesos do modelo" }).click();
  await expect(slider).toHaveAttribute("aria-valuenow", "700");
  await expect(page.getByText("Modo: pesquisa documental")).toHaveCount(0);
  await expect(
    page.getByRole("img", { name: /Contribuições por critério/ }),
  ).toBeVisible();
  await page.screenshot({
    path: test.info().outputPath("laboratorio-ativo.png"),
    fullPage: true,
  });
  const axe = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
    .analyze();
  expect(axe.violations).toEqual([]);
});
test("erros de rede são visíveis e não fabricam dados", async ({ page }) => {
  await page.route("**/data/manifest.json", (route) =>
    route.fulfill({ status: 503, body: "Unavailable" }),
  );
  await page.goto("./");
  await expect(page.getByRole("alert")).toContainText(
    "O arquivo não carregou",
    { timeout: 15000 },
  );
  await expect(
    page.getByRole("button", { name: "Tentar novamente" }),
  ).toBeVisible();
});

test("Brasileirão 2025: mostra classificação documentada sem ligar ao ranking", async ({ page }) => {
  await page.goto("./#/competicoes/brasileirao/edicoes/brasileirao:2025");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Campeonato Brasileiro · 2025");
  const standings = page.getByRole("table", { name: "20 clubes · pontos da competição" });
  await expect(standings.locator("tbody tr")).toHaveCount(20);
  await expect(standings.getByRole("row").filter({ hasText: /Mirassol.*67/ })).toBeVisible();
  await page.getByText("Registros e fontes da edição", { exact: true }).click();
  const table = page.getByRole("table", { name: "Registros esportivos e sua procedência — separados da pontuação IGFB" });
  await expect(table.getByRole("row").filter({ hasText: "Rebaixamento esportivo" })).toHaveCount(4);
  await expect(page.getByText("Pontos da competição, não do ranking", { exact: false })).toBeVisible();
  await page.goto("./#/competicoes/brasileirao/edicoes/brasileirao:1987");
  const disputed = page.getByRole("row").filter({ hasText: "Contestado" });
  await disputed.getByText("Fontes e revisão", { exact: true }).click();
  await expect(disputed.getByText("A RDP 06/2011 revoga", { exact: false })).toBeVisible();
});

test("aceite histórico limitado não desbloqueia ranking", async ({ page }) => {
  await page.goto("./#/competicoes/brasileirao/edicoes/brasileirao:1971");
  const accepted = page.locator("section").filter({
    has: page.getByRole("heading", { name: "Campeão homologado no IGFB" }),
  });
  await expect(accepted.getByRole("link", { name: "Atlético-MG" })).toBeVisible();
  await page.goto("./#/competicoes/brasileirao/edicoes/brasileirao:1987");
  await expect(page.getByRole("heading", { name: "Campeão homologado no IGFB" })).toHaveCount(0);
  await page.goto("./#/ranking");
  await expect(page.getByText("Publicação bloqueada")).toBeVisible();
  await expect(page.locator(".gate-stat strong")).toHaveText("54");
});

test("Brasileirão 2026 aparece para consulta e fica fora do ranking", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("link", { name: `Temporada ${exportedSeason}`, exact: true }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(`Temporada ${exportedSeason}`);
  // The home link follows the current calendar year; keep the 2026 evidence test anchored to 2026.
  if (exportedSeason !== 2026) {
    await page.getByRole("combobox", { name: "Temporada" }).click();
    await page.getByRole("option", { name: "2026", exact: true }).click();
  }
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Temporada 2026");
  await expect(page.getByText("Consulta · fora do ranking")).toBeVisible();
  await page.getByRole("link", { name: /Campeonato Brasileiro/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Campeonato Brasileiro · 2026");
  const table = page.getByRole("table", { name: "20 clubes · pontos da competição" });
  await expect(table.locator("tbody tr")).toHaveCount(20);
  await expect(table.getByRole("row").filter({ hasText: /Flamengo.*82/ })).toBeVisible();
  await expect(table.getByRole("row").filter({ hasText: /Chapecoense.*25/ })).toBeVisible();
  for (const [club, difference] of [
    ["Cruzeiro", "+11"], ["Fluminense", "+13"], ["Athletico-PR", "+6"],
    ["Santos", "+5"], ["Corinthians", "+3"], ["Internacional", "-8"],
  ] as const) {
    const row = table.getByRole("row").filter({ has: page.getByRole("link", { name: club, exact: true }) });
    await expect(row.getByRole("cell").last()).toHaveText(difference);
  }

  await expect(table.getByRole("row", { name: /Remo/ }).locator("img")).toBeVisible();
  await expect(table.getByRole("row", { name: /Chapecoense/ }).locator("img")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Campeão homologado no IGFB" })).toHaveCount(0);
  await expect(page.getByRole("link", { name: "Fonte: CBF", exact: true })).toBeVisible();
  await page.getByRole("combobox", { name: "Temporada" }).selectOption("brasileirao:2024");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Campeonato Brasileiro · 2024");
  await expect(page.getByRole("table", { name: "20 clubes · pontos da competição" }).locator("tbody tr")).toHaveCount(20);
  await page.goto("./#/linha-do-tempo?ano=2026&competicao=brasileirao");
  await expect(page.getByRole("button", { name: /2026/ })).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByText("Campeão:", { exact: true })).toBeVisible();
});

test("Libertadores e Copa do Brasil abrem na mesma navegação de temporadas", async ({ page }) => {
  await page.goto("./#/temporada?ano=2026");
  await page.getByRole("link", { name: /Libertadores/ }).click();
  const final = page.getByRole("table", { name: "Campeão e vice da edição" });
  await expect(final.getByRole("row").filter({ hasText: /Campeão.*Palmeiras/ })).toBeVisible();
  await expect(final.getByRole("row").filter({ hasText: /Vice-campeão.*Estudiantes/ })).toBeVisible();
  await page.getByRole("combobox", { name: "Temporada" }).selectOption("libertadores:2023");
  await expect(final.getByRole("row").filter({ hasText: /Vice-campeão.*Boca Juniors/ })).toBeVisible();
  await page.goto("./#/temporada?ano=2026");
  await page.getByRole("link", { name: /Copa do Brasil/ }).click();
  await expect(final.locator("tbody tr")).toHaveCount(2);
  await expect(final.getByRole("row").filter({ hasText: /Campeão.*Palmeiras/ })).toBeVisible();
  await expect(final.getByRole("row").filter({ hasText: /Vice-campeão.*Grêmio/ })).toBeVisible();
  await page.getByRole("combobox", { name: "Temporada" }).selectOption("copa_do_brasil:2005");
  await expect(final.getByRole("row").filter({ hasText: /Campeão.*Paulista/ }).getByRole("link", { name: /Paulista/ }))
    .toHaveAttribute("href", /clubes\/paulista_jundiai$/);
});

test("Estaduais têm filtro direto e a mesma página de temporada", async ({ page }) => {
  await page.goto("./#/temporada?ano=2026");
  await page.getByRole("link", { name: "Estaduais", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Campeonato Carioca" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Campeonato Paulista" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Campeonato Mineiro" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Campeonato Gaúcho" })).toBeVisible();
  for (const competition of ["Baiano", "Pernambucano", "Cearense", "Paranaense", "Catarinense"]) {
    await expect(page.getByRole("heading", { name: `Campeonato ${competition}`, exact: true })).toBeVisible();
  }
  await expect(page.getByRole("heading", { name: "Libertadores", exact: true })).toHaveCount(0);
  await page.getByRole("heading", { name: "Campeonato Carioca" }).click();
  await page.getByRole("link", { name: /2026/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Campeonato Carioca · 2026");
  const results = page.getByRole("table", { name: "Campeão e vice da edição" });
  await expect(results.getByText("Flamengo", { exact: true })).toBeVisible();
  await expect(results.getByText("Fluminense", { exact: true })).toBeVisible();
  await page.getByRole("combobox", { name: "Temporada" }).selectOption("carioca:2024");
  await expect(results.getByText("Nova Iguaçu", { exact: true })).toBeVisible();
});

test("Final do Catarinense mostra os dois clubes e a fonte da federação", async ({ page }) => {
  await page.goto("./#/competicoes?abrangencia=state");
  const header = page.getByRole("heading", { name: "Campeonato Catarinense", exact: true });
  await header.click();
  await page.getByRole("link", { name: /2026/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Campeonato Catarinense · 2026");
  const results = page.getByRole("table", { name: "Campeão e vice da edição" });
  await expect(results.getByText("Barra FC", { exact: true })).toBeVisible();
  await expect(results.getByText("Chapecoense", { exact: true })).toBeVisible();
  // The summary has one federation link; the detailed record evidence may
  // legitimately cite the same URL in multiple rows.
  const final = page.getByRole("region", { name: "Final", exact: true });
  await expect(final.getByRole("link", { name: "Fonte: FCF-SC", exact: true }))
    .toHaveAttribute("href", "https://fcf.com.br/barra-fc-e-o-campeao-do-catarinense-fort-atacadista-2026/");
  const details = page.locator("details").filter({ has: page.getByText("Registros e fontes da edição", { exact: true }) });
  await details.locator(":scope > summary").click();
  const records = details.getByRole("table", { name: "Registros esportivos e sua procedência — separados da pontuação IGFB" });
  await expect(records.getByRole("row").filter({ hasText: /Final — ida.*Barra FC.*Chapecoense.*3 × 1/ })).toBeVisible();
  await expect(records.getByRole("row").filter({ hasText: /Final — volta.*Chapecoense.*Barra FC.*1 × 0/ })).toBeVisible();
  await page.getByRole("combobox", { name: "Temporada" }).selectOption("catarinense:2025");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Campeonato Catarinense · 2025");
  await expect(results.getByRole("link", { name: "Avaí", exact: true })).toBeVisible();
  await expect(results.getByRole("link", { name: "Chapecoense", exact: true })).toBeVisible();
  await expect(final.getByRole("link", { name: "Fonte: FCF-SC", exact: true }))
    .toHaveAttribute("href", "https://fcf.com.br/avai-e-o-campeao-do-catarinense-fort-atacadista-2025/");
  if ((await details.getAttribute("open")) === null) await details.locator(":scope > summary").click();
  await expect(records.getByRole("row").filter({ hasText: /Final — volta.*melhor campanha na primeira fase/ })).toContainText("1 × 1");

});

test("ficha editorial de São José-RS mostra fonte sem sugerir pontuação", async ({ page }) => {
  await page.goto("./#/clubes");
  await page.getByRole("textbox", { name: "Buscar clube" }).fill("sao jose");
  const card = page.getByRole("link", { name: /São José-RS/ });
  await expect(card).toContainText("1 fonte");
  await card.click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("São José-RS");
  await expect(page.getByText("Porto Alegre · RS", { exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "CBF", exact: true }))
    .toHaveAttribute("href", /serie-d\/2025\/20319$/);
  await expect(page.getByText("Dados ainda não homologados", { exact: true })).toBeVisible();
});
