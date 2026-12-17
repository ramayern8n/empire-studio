# PLAYER 2 · Ep. 1 — Melhorias por cena, cotação de vozes e viabilidade de render (17/12/2026, 05:50)

Complementa a [auditoria](player-2-auditoria-nova-20261217.md). Nada foi renderizado em definitivo nem gasto em créditos.

## 1. Vídeo de estudo do episódio inteiro (pronto)

`empire-studio-blender/projects/player2_ep1/estudo_episodio/Player2-Ep1-estudo-completo.mp4` — **11:06** (666 s), 1280×720.
Abertura do Astra (40 s, com os 8 áudios) + as 8 pranchas de cada bloco B1–B9 seguradas no tempo real do mix de áudio. É só para avaliar ritmo, falas e cenários. **Não é animação.** Refazer: `python estudo_episodio/build_study.py`.

Duração real medida nos 9 mixes: B1 1:25 · B2 1:36 · B3 0:52 · B4 0:58 · B5 0:47 · B6 1:30 · B7 0:39 · B8 1:32 · B9 1:08 = 10:26, + 0:40 de abertura = **11:06 (19.979 quadros)**. É maior que os 9:05–9:30 do plano.

Fato importante: **nenhum script de bloco tem Speed, Cristiano, MrBeast, Cervo ou Coruja ainda** (`grep` nos `ep1_block01..09`). Tudo isso da v4 está só no roteiro.

## 2. O que dá para melhorar (com onde entra o Cervo)

### Cervo de 99 Noites passando no corredor (sua ideia)
- **B1, corredor (sete dias antes):** o Cervo atravessa o fundo do corredor, de lado, com rastro de pixels/glitch fino e sombra projetada. Os alunos não reagem (modo oculto); **só o Kyle, que é Player 1, vira a cabeça**. Quem assiste de novo no B4 entende: a entidade já vazava desde setembro. Funciona como easter egg para a criançada ("olha o Cervo!") e como pista.
- **Uso como vilão nos próximos episódios** (a bíblia já põe o bando no Ep. 2): marcar no Ep. 1 três aparições — glitch no corredor (B1), mini-boss (B4), olhos no reflexo da vitrine (B7, opcional). No Ep. 2 vira o "alfa" do bando; no Ep. 3 é libertado com o servidor. Assim ele é fio condutor e não só mini-chefe. Isso precisa do seu OK por mexer no roteiro.
- Já testado no motor: `roblox_library.load_roblox_creature('deer_99nights', ...)` (2,2 m, pupilas pretas, escleras brancas). Sem esqueleto: para andar precisa agrupar peças em pivôs (pernas/cabeça).
- Imagens-conceito: **estão na fila** (seção 5), não saíram ainda.

### Por bloco (do que vi nas pranchas v3)
| Bloco | Problema | Melhoria |
|---|---|---|
| Abertura | estudo, não animado; 2 relógios; Josh/Speed/MrBeast não plantados | animar; um relógio; Josh, Speed com celular e MrBeast com maleta na arquibancada leste (já há Erik, Maya, Marcus, coelho e os 2 pets) |
| B1 corredor | paredes bege lisas, lado direito vazio | Cervo ao fundo, cartaz da Semana de Esportes com #7, cone de piso molhado (Sculta), banner, reflexo no piso, mochilas e papéis |
| B1 refeitório | poucos alunos, nada contando história | Speed na live, CaseOh com 4 bandejas (e a almôndega do boné), Noob/Bacon em mesas diferentes |
| B1/B9 casa da Nana | cozinha plana (B9 quase sem profundidade) | luz de janela, vapor da sopa, close da colher, ímãs na geladeira, troféu 1985 sempre no fundo |
| B2 quarto | liso | pôsteres, mochila, luz azul do HUD no rosto, escova de dentes como dedo |
| B2/B5 pátio | chão e céu vazios | árvores/grama Poly Haven em 3 camadas, multidão, poeira na corrida, ônibus |
| B3 | carrinho com 40 bolas é o centro | colchonetes, cone, câmera baixa; cada arremesso com o mesmo enquadramento do punho do Kyle (regra aprendida) |
| B4 bosque | sem clima de noite | fog baixa, farol da bike desenhando o caminho, Coruja no galho, ovo de gelo brilhando, Cristiano no campo |
| B6 mansão | cenário bom, cena pode ser mais vazia ainda | cadeira vazia em primeiro plano e Kyle pequeno ao fundo, sem música |
| B7 | ginásio 3 h da manhã | só luz de emergência, sem torcida, tampa da garrafa rolando |
| B8 | chefe quase silhueta no anel; muita informação junta | luz de contorno forte, escala de 3,5–5 m, cameos reagindo (MrBeast maleta fecha, Speed late, Cristiano bicicleta) |
| Todos | figurantes | **remover as peças `Fix*` do `school_gym`** (cópia nova), checar joelhos/tornozelos/mãos nos 18 figurantes, sem personagem repetido no mesmo plano |

## 3. Cotação de vozes (só orçamento — **nada foi gerado**)

Saldo ElevenLabs: **13.409 de 54.103 usados** (≈ 40.700 sobrando; plano Starter, desconto de lançamento de 50 % ligado).

| Personagem | Falas (v4) | Custo (1 take) | Voz |
|---|---|---|---|
| **Speed** | 4 falas (YO CHAT!…, corrida/backflip, WAIT—HE'S FASTER…, ARF! ARF!) | **154 créditos** | **já aprovada hoje no `voices.json`: Caliph – Upbeat Gamer** (não precisa escolher) |
| **Cristiano** | "Fast feet, kid…" + "Watch this, kid… SIIIUUU!" | **54,5 créditos** | a escolher |
| **MrBeast** | "Okay… I'm definitely doubling the prize money." | **29 créditos** | a escolher |
| Erik | 1 fala | 0 — já existe `v137_erik.wav` | aprovar o áudio antigo |
| **Bloco 4 novo + System** (Cristiano/Cervo/Byte: 'ERROR: TOO HIGH', Josh 'stop scanning…', System 'Midnight Bonus Dungeon', Josh 'THAT'S THE DEER…', Brian 'It HATES bright light…', 'Overclock! Speed AND control!', 'Boss defeated…', Josh 'Call him Byte!', System 'Tuna… barking backflip?!', Brian 'Three days until Friday's finals…') | 10 falas, **nunca gravadas** | **356,5 créditos** (cotação `estimate_only`) | vozes já aprovadas (Brian Geno, Josh Matt Marlow, System Zach) |
| **Total real** | | **≈ 594 créditos (≈ 1,1 % da cota do mês)** — corrige os 237,5 da primeira cotação, que não incluía o B4 | |

Candidatas (já gravadas em `data/voices.json` com `approved: false`; os links são as amostras grátis do ElevenLabs):
- **Cristiano:** [NPG – inglês com leve sotaque português](https://api.us.elevenlabs.io/v1/voices/IFVzyL99EIKUYG49VeAd/previews/audio?payload=eyJ2b2ljZV9zb3VyY2UiOiJjdXN0b20iLCJ1c2VyX2lkIjoiMFdzRFdHTExYUGhUVENmSGdpUHBIRXoyS29GMyIsImZpbGVuYW1lIjoiMGNkZjdiMTAtYTg4NS00Njc0LWIzYzItZjUwMGJlYzVmNWRhLm1wMyIsInRpbWVzdGFtcCI6MTc5NzQ5NDQwMDAwMDAwMH0%3D) · [Thalisson – sotaque brasileiro caloroso](https://storage.googleapis.com/eleven-public-prod/database/workspace/69569f577fd148728a6c65fb6d802007/voices/BQphQtFJJQbNJ2aSC6QE/38b37b3a-a58c-4063-8df7-2a02293f618b.mp3)
- **MrBeast:** [Noah – youtuber americano](https://storage.googleapis.com/eleven-public-prod/database/workspace/6fcc20094c244f9997a9383f4000e0e4/voices/ETweXjT8VLS7zRMHnM65/6cb46b53-da85-4a36-8da7-35bb4d541828.mp3) · [Chase – conteúdo digital](https://storage.googleapis.com/eleven-public-prod/database/workspace/a88cc6d8ea7c49d9bde0d801e6cda3e6/voices/6AeMEyThQGg0j3LDTqnQ/UJG8VMffxcDBbP3k7VNC.mp3) · [Zeko – animado e simpático](https://storage.googleapis.com/eleven-public-prod/database/workspace/1335ab5eab0342369e3580e204867010/voices/NbwUXrHWHf4AU3TvmqfP/b3f255e8-d70a-44ff-b1b8-53c7eb404812.mp3)

Depois da sua escolha: grava `voice_id` + `approved: true` no `voices.json` e salva cada fala em `sfx/voz/<personagem>_<frase>.wav` para reaproveitar em outros vídeos sem pagar de novo.

## 4. Viabilidade de render até as 15:00

Medições: Cycles 1080p ≈ 4–5 s/quadro com a GPU livre; EEVEE Raytracing ≈ 0,6–1,5 s/quadro; revisão do Astra (Cycles 720p, 6 spp) ≈ 9–10 s/quadro.

**Agora a máquina está saturada**: 3 renders do Speed na GPU (VRAM 7,7/8 GB) e só ~1,8 GB de RAM livres dos 24 GB. Um teste meu de render do corredor **falhou por falta de memória** (não derrubou os outros). Pelos quadros gerados, os 3 renders do Speed devem terminar por volta de 07:00–08:00 (estimativa, não garantida).

| Opção | Quadros | Tempo com GPU livre | Dá antes das 15:00? |
|---|---|---|---|
| Episódio inteiro **final** 1080p, todas as melhorias | ~20.000 | 20–110 h (EEVEE→Cycles) + o trabalho de animar v4 e melhorar cenários | **Não** |
| Episódio inteiro **rascunho animado** 720p EEVEE, blocos v3 como estão + abertura | ~20.000 | ≈ 3–5 h (estimativa; precisa medir 1 bloco) | Sim, só como rascunho para avaliar, sem as melhorias novas |
| **Abertura final** 1080p (hero em Cycles, resto EEVEE) | 1.200 | ≈ 1–2 h | Sim, se aprovada antes de sair |
| Abertura + B1 como **Short 1** vertical | ~3.700 | ≈ 1,5–2,5 h | Sim, com roteiro v4.1 definido |
| Rushar Shorts curtos (os 3 do Speed já em render) | — | — | Já em andamento |

Recomendação: não renderizar o final do episódio antes de viajar. Usar a janela para (1) a abertura, (2) o rascunho animado ou o Short 1, e deixar as melhorias dos outros blocos para quando você voltar. Render só roda se o PC ficar ligado e sem suspender.

## 5. Fila de imagens-conceito (rodando em segundo plano)

Script `projects/player2_ep1/nova_conceitos/render_conceitos.py` + `queue_conceitos.ps1`: espera RAM livre > 7 GB e VRAM em uso < 3 GB e só então renderiza 1280×720: `hall_deer` (2 planos: câmera do B1 com o Cervo ao fundo e plano de revelação), `cafe_cameos` (Speed, CaseOh, Noob no refeitório) e `gym_cameos` (Josh, Speed e MrBeast na arquibancada). Saída em `nova_conceitos/out/`; log em `nova_conceitos/out/queue.log`. Não encerra nenhum processo de ninguém.

## 6. Achado de áudio: os mixes em disco são da versão antiga

Comparando os 308 arquivos de `audio/lines` com as falas citadas na proposta v4.1, **27 falas gravadas (~100 s) não estão mais na v4/v4.1** e o **B4 inteiro** em disco é o treino antigo (Nana, locutor, Josh comendo salgadinho), sem Cervo, Cristiano ou Byte. Por bloco, fala que sai: B1 4,6 s · B2 20,8 s · B3 3,3 s · B4 35,8 s · B5 16,1 s · B8 12,7 s · B9 6,6 s. Portanto **o áudio do vídeo de estudo ainda é, em parte, o da v3** (por exemplo B2 "Did you drink the cafeteria milk again?" e B4 inteiro). Remontar os mixes na v4.1 não gasta crédito: é cortar as 27 falas e reencaixar os tempos (depois de o roteiro ser aprovado). A lista exata está em `projects/player2_ep1/audio/` + a comparação acima.

## 7. Props novos (Sculta, compilados sem Blender)

Em `empire-studio-blender/assets/props/sculta/`, todos `WT=ok NM=0`, com `.sculta`, `.glb` e prévia:
- `prop_silver_briefcase` — maleta de prêmio do MrBeast (alumínio, fechos dourados, alça, selo azul).
- `prop_frost_egg` — Ovo Mítico de Gelo do B4 (casca azul, núcleo ciano brilhante, rachadura, cacos de gelo, base de neve).
- `prop_live_phone_rig` — pau de selfie com celular e ring light para as lives do Speed (B1 e B5).
Falta apenas ligá-los nas cenas (feito quando for renderizar). Sem teste em cena nem render.
