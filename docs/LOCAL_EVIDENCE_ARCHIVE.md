# Recuperação documental local — IGFB

O coletor experimental anterior registrava apenas o hash de texto extraído.
O novo comando usa os IDs canônicos das pistas CBF e preserva os bytes da resposta
HTTP, com SHA-256, URL solicitada, URL final, tipo de conteúdo, data UTC, fonte e
edições vinculadas. Não modifica o inventário público.

## Executar

Antes de copiar qualquer documento, conferir as condições de uso da fonte.
Não redistribuir automaticamente notícias ou documentos protegidos.

```sh
python -m igfb_agent.acquire_evidence cbf-atletico-2021 \
  --archive-root "$HOME/igfb-arquivo-local" --allow-local-copy
python -m igfb_agent.evidence_inventory "$HOME/igfb-arquivo-local/evidence_inventory.json" \
  --root "$HOME/igfb-arquivo-local"
```

O diretório deve ficar fora do checkout e ser mantido em armazenamento privado
com backup e acesso restrito pelo operador. A opção de confirmação permite a
cópia local, não a redistribuição. Não fazer commit desse diretório.
A coleta é deliberadamente unitária, sem scraping em massa, sem dependências
novas, sem bypass de bloqueios e sem execução do HTML recebido.
O comando aceita HTTPS CBF, HTML ou PDF, limita o corpo a 5 MB e rejeita
redirecionamentos externos, tipos incompatíveis e inventários adulterados.
Executar apenas um processo de aquisição por diretório de arquivo.

## Revisão

Uma fonte pode cobrir várias temporadas: o mesmo blob é salvo uma vez e
referenciado por entradas distintas no inventário. Repetir o mesmo conteúdo
é idempotente; alterações de bytes preservam as versões anteriores.
A quantidade de entradas não é a quantidade de documentos únicos ou de
temporadas; o relatório distingue os três números.

Uma resposta com formato válido pode ainda ser uma página errada, aviso ou
documento sem a afirmação esperada. Verificar manualmente o conteúdo, identidade
da fonte, data e relação com cada edição, inclusive a divergência de 1987.
A coleta não modifica candidatos, não cria títulos, não calcula pontuação e
não homologa. O inventário público continua vazio até existir um mecanismo
de armazenamento autorizado, recuperável e verificável pelo projeto.
Não transformar arquivo local sem acesso compartilhado em evidência pública.

Para testar a reconciliação com o inventário privado sem publicá-lo:
```sh
python -c 'from pathlib import Path; from igfb_agent.evidence_reconciliation import reconcile_evidence; p=Path.home()/"igfb-arquivo-local"; r=reconcile_evidence(root=p, inventory_path=p/"evidence_inventory.json"); print(r["verified_archives"],r["archived_candidate_count"],r["approved_results"])'
```
