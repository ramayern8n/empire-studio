---
name: empire-video
description: ROTEADOR de todo vídeo da Empire Studios. Use SEMPRE primeiro quando o usuário pedir um vídeo, Short, remix, historinha, episódio, "próximo vídeo", ou mandar um clipe para recriar. Em 3 perguntas decide o FORMATO (remix, short original, historinha, episódio longo) e a ROTA de render (Código ou Blender), diz a escolha ao dono em 1 frase e carrega só as skills certas. Não produz nada sozinha.
---

# Empire Video — roteador (criado em 2026-12-17)

Objetivo do canal: **qualidade que os outros canais de Roblox não têm** (história boa, luz, efeitos, voz, som), sem gastar créditos de IA à toa. Por isso o trabalho é separado em 3 camadas pequenas. Carregue só o necessário.

```
CAMADA 1  núcleo      empire-core            regras comuns (elenco, voz, som, gates, Drive)
CAMADA 2  formato     empire-format-*        COMO contar (roteiro, ritmo, estrutura)
CAMADA 3  rota        empire-route-*         COM O QUE renderizar (Código / Blender)
```
O formato produz **dados** (roteiro, `shots.json`, `words.json`, áudio). A rota só transforma dados em imagem. Assim o mesmo roteiro serve para qualquer rota e para o Mac.

## Pergunta 1 — qual formato?

| Pedido do dono | Formato | Skill |
|---|---|---|
| Clipe viral para recriar (13–20 s) | Remix | `empire-studios-funny-remix` |
| Short original ≤ 60 s | Short original | `empire-format-historinha` (modo curto) |
| História vertical de 2–3 min | Historinha | `empire-format-historinha` |
| Episódio horizontal 5–11 min (Player 2 etc.) | Episódio | `empire-format-episode` (+ historinha para a escrita) |
| Personagem novo a partir de imagem | Elenco | `empire-studios-story-video` → `references/characters.md` |

## Pergunta 2 — qual rota?

| Situação | Rota | Skill |
|---|---|---|
| Piada simples, objeto opaco, precisa sair em minutos | **Código** (Remotion + Three.js) | `empire-studios-story-video` (estágios 4–8) e `docs/escolher-rota-codigo-ou-blender.md` |
| Vidro, líquido, fogo realista, DOF de rosto, natureza fotogramétrica | **Blender 5.2** | `blender-core` + `empire-studio/docs/empire-cinema-master-playbook.md` |
| Vídeo importante | **Híbrido**: corpo na rota rápida, 1–3 planos heróis em Blender | junte no ffmpeg a 30 fps |

Regras de desempate: **Mac → Código** (Blender só para cenário e props). **GPU ocupada → Código.** **Dúvida → a mais rápida e peça look board.**

> **Roblox Studio foi DESCARTADO pelo dono em 17/12/2026** (visual feio; o vídeo de referência não foi feito nele). Não use `empire-route-studio`. Rotas válidas: só Código e Blender.

## Pergunta 3 — diga ao dono em 1 frase
Exemplo: "Isto é uma Historinha; vou renderizar pela rota Código (rápida, sai igual no Mac) e fazer o roteiro em 400 palavras com gancho e cliffhanger."

## Gates comuns (todos os formatos)
Pare e espere o "sim" em: título/premissa → roteiro → voz → look board → render final. Nunca baixe nada nem gaste crédito de ElevenLabs sem estimativa e "sim". Só vídeo aprovado vai para `save_final.py` (regras no `CLAUDE.md` do projeto).

## Economia de token e de tempo (o gargalo real é a cota semanal)
1. Um vídeo por conversa. Retome por `ESTADO-ATUAL-PROJETOS.md`, não por histórico.
2. Roteiro e shot list são **arquivos**; edite o arquivo, não reescreva no chat.
3. Reuse cenários e elenco. Cada cenário novo entra na biblioteca de sets; episódio seguinte começa com 70% pronto.
4. Look board (poucos quadros) antes de qualquer render longo. Render longo só com "sim".
5. Registre cada etapa no `empire-studio/docs/cost_log.md`.
