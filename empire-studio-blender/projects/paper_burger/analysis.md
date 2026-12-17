# paper_burger — análise do clipe (17/12/2026)

**Fonte:** `ref/src.webm` ("He bit the burger... it was PAPER"), 13,44 s, 1080×1920, ~30 fps, áudio opus estéreo.
Pranchas: `ref/sheet.png` (3 fps, clipe inteiro), `ref/sheetA.png` e `ref/sheetB.png` (4 fps, parte Roblox, a partir de 4,6 s).
O vídeo já vem no formato Funny Remix: **clipe real (3,47 s) + versão Roblox (~10 s)**. A nossa versão repete a estrutura e troca o personagem azul pelo Brian.

## Premissa em uma frase
O hambúrguer que o cara morde é só um papel impresso. Na versão Roblox, o personagem percebe, vai até o pôster "MEGA BURGER" e arranca de lá o hambúrguer de verdade, que sai gigante.

## Momentos (cortes medidos por detecção de cena)

| t (s) | Parte | Ação | Câmera | Som (só níveis medidos) |
|---|---|---|---|---|
| 0,00–2,63 | Real | Homem de camisa xadrez vermelha morde o "hambúrguer", mastiga com esforço, morde de novo e o papel rasga | Fixa, close vertical, cortina branca ao fundo | Mastigação contínua, -15 dB |
| 2,63–3,47 | Real | Pedaços de papel na boca, folha de alface presa no lábio, ele olha de lado | Close | -16 dB, depois cai |
| 3,47–4,77 | Roblox | Plano geral: o personagem em pé na calçada da loja, hambúrguer na mão, dá a mordida | Aberta, olhar de rua | -23 a -28 dB (ambiente) |
| 4,77–5,57 | Roblox | Close da mordida, olho espremido, tira de papel pendurada no canto da boca | 85 mm, rosto cheio | pico -12 dB em 5,75 (mordida/crocante) |
| 5,57–6,17 | Roblox | Peito: mãos seguram o hambúrguer mordido, borda branca de papel aparece no buraco | Média, câmera baixa | -17 a -23 dB |
| 6,17–6,93 | Roblox | Rosto: olhar entediado, olhos deslizam de lado, sorriso de canto nasce | Close, leve push-in | -21 a -25 dB |
| 6,93–7,53 | Roblox | Insert do pôster "NEW! MEGA BURGER ONLY $4.99 / BUN BUN BURGERS", zoom rápido | Insert, push-in | whoosh -15/-14 dB em 7,0–7,25 |
| 7,53–8,03 | Roblox | Ele sai andando animado em direção ao pôster (lado direito do quadro) | Aberta, tracking | -20 a -24 dB |
| 8,10–8,87 | Roblox | Por trás, ele chega no pôster e puxa o hambúrguer para fora | Média, de costas | -22 dB, sobe a -17 no fim |
| 8,87–9,37 | Roblox | Hambúrguer gigante voa pela calçada, desfocado | Lateral, rua profunda | -17 a -15 dB (rajada + impacto) |
| 9,37–10,83 | Roblox | Hambúrguer gigante parado ao lado dele; pôster com buraco preto no formato; migalhas, fumaça, papel no chão | Aberta fixa | -22 a -16 dB (pousos/quiques) |
| 10,83–13,44 | Roblox | **Close segurado 2,6 s**: sorriso presunçoso, pão gigante enche o lado direito, o pão balança e empurra a cabeça (cabelo pula), volta ao sorriso | Close fixo | -15 a -22 dB, termina limpo |

## Cenário do original
Fachada de tijolo vermelho com toldo listrado vermelho/branco, letreiro "BUN BUN BURGERS", janela de atendimento com balcão de madeira, placa neon "OPEN", calçada de tijolos em espinha de peixe, rua de asfalto com faixa branca, prédio bege com janelas do outro lado, sol forte vindo de cima, sombras duras. Pôster emoldurado em preto na parede de tijolo.

## Checagem das regras do formato
- Piada entendida em 1–2 s: sim (morde, é papel).
- Clipe real: 3,47 s (cabe em 3–5 s). Corte na última imagem do rosto de lado com a alface no lábio.
- Terminar em reação segurada: sim, 2,6 s no original; mantemos 2,5 s.
- O original já tem uma escalada só (pôster vira hambúrguer real). Mantida.

## O que o nosso estúdio já tem
- Brian canônico, faces `deadpanFlat`, `doneStare`, `skeptical`, `smug`, `laugh`.
- Texturas 2K: `red_brick_03`, `asphalt_02`, `beige_wall_001`; set `london_promenade.blend` como base de rua.
- Props Sculta úteis: `pet_adoptme_ginger_cat`, `prop_rubber_duck`, `prop_icecream_cone`/`_dirty`, `prop_air_pump`, `prop_wet_floor_cone`.
- Não existe: hambúrguer (nenhum modelo), pôster, loja de hambúrguer, calçada em espinha de peixe.

## Sobre o som
A análise mede só níveis, não o conteúdo. Para a parte real mantemos o áudio original; a parte Roblox leva efeitos nossos (tabela no `gag_script.md`).
