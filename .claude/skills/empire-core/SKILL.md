---
name: empire-core
description: Regras comuns a TODO vídeo da Empire Studios, independentes de formato e rota — identidade, elenco canônico (Brian), vozes e áudio, idioma, aprovações, cota de IA, entrega no Drive. Carregue junto com qualquer skill empire-format-*.
---

# Empire Core — o que vale sempre (criado em 2026-12-17)

## Quem somos
Canal infantil/geral de histórias e remixes com personagens blocky estilo Roblox, para público global: **roteiros, títulos e legendas em inglês**; conversa com o dono em **português do Brasil**, palavras simples e respostas curtas. O diferencial é **qualidade**: história boa, luz, efeitos, voz e som melhores que os canais de Roblox comuns.

## Elenco
- **Brian é a estrela e o narrador** ("eu"). Definição fixa em `empire-studio/data/cast.json`; **sempre roxo com o símbolo ES, boné normal/para trás**, nunca a roupa da pessoa do clipe. Roxo é reservado a ele.
- Elenco novo a partir de imagem: `empire-studios-story-video/references/characters.md`, refinamento em rodadas até o dono dizer "bom".
- Inventário vivo (vídeos, sets, cameos, props Sculta, vozes): `ESTADO-ATUAL-PROJETOS.md`.

## Voz e som
- Voz do Brian fixa em `empire-studio/data/voices.json`. ElevenLabs: **estimativa de créditos + "sim" antes de gerar**, uma tomada, cota de 30k/mês dividida com os jogos, reuse faixas. Sem linha de crédito em música.
- Em remix, reuse o áudio original do clipe e troque só o personagem.
- SFX: biblioteca em `empire-studio/sfx/` (`usage.md`) antes de gerar novos. Música só em cena de ação/terror, baixa.
- Não dá para ouvir a mixagem: diga ao dono onde cada som foi colocado e peça para ouvir.

## Aprovação e custo
- Gates: título/premissa → roteiro → voz → look board → render final. Nada de prévias nem versões de teste entregues como finais.
- Pergunte antes de baixar qualquer coisa. Peça "sim" antes de render longo ou de gastar crédito.
- Registre cada etapa em `empire-studio/docs/cost_log.md`.

## Entrega
Só vídeo aprovado: `python empire-studio/scripts/save_final.py <mp4> "Nome em Inglês" --social textos.json` (classifica Shorts / Historinhas / Videos longos, numera, manda ao Drive). A saída tem de terminar com `Drive ok`. Regras completas de `textos.json` no `CLAUDE.md` do projeto.

## Vertical e retenção
Tudo vertical 9:16, exceto episódios longos 16:9. Algo muda na tela a cada 1–3 s para o público infantil; ação sempre legível.
