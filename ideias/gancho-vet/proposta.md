# Proposta: Brian's Vet Escape (remix do "Never say 'vet' in front of your dog")

Referência: `ref_vet.webm` (16,3 s, 1080x1920, VP9). Parte real 0–2,9 s; parte Roblox 2,9–16,3 s (13,4 s). Contact sheet em `sheet.png`.
Status: **só roteiro. Nada de GPU usada, nada construído ainda.**

## Análise do vídeo de referência
**Parte real (0–2,9 s):** chihuahua caramelo com peitoral azul no banco de trás de um táxi vermelho, em pé, olhando pela janela. Pula pra fora do carro andando, cai na rua e sai correndo (a câmera pega a porta preta passando e o cachorro pequeno atrás). Garrafa d'água no bolso da porta aparece no meio do pulo. Corte no cachorro correndo.

**Parte Roblox (2,9–16,3 s), ritmo medido (cortes em 4,3 / 5,5 / 6,6 / 8,6 / 9,4):**
| Tempo | O que acontece |
|---|---|
| 2,9–4,3 | Motorista (cabelo azul) sorrindo, segura copo, abre a boca (fala "vet"). Placa "VET CLINIC" atrás da janela |
| 4,3–5,5 | Banco de trás: o cachorro branco ouve, orelha levanta, vira a cabeça |
| 5,5–6,6 | Mesmo plano, cachorro nervoso olhando pra porta |
| 6,6–8,6 | Plano aberto da rua: porta abre, SOLTA do carro e cai; cachorro pula em cima dela |
| 8,6–9,4 | Motorista vira a cabeça (olhos arregalados, boca aberta) |
| 9,4–12,5 | Cachorro "surfando" na porta com faíscas amarelas; close com óculos escuros aparecendo |
| 12,5–16,3 | Motorista cara de paisagem, depois meio sorriso com a língua, segurado ~3 s |

Pontos fracos do original: cenário e cachorro realista demais (nada de "fofura"), nenhum payoff depois dos óculos, o fim é longo (3 s).
**Avisos honestos:** não transcrevi o áudio do clipe (só medi cortes). Pelo que vi, o motorista fala "vet" no primeiro plano Roblox, mas a frase exata não sei.

## Nossa versão: "Brian's Vet Escape" (~15,5 s)
Premissa levada ao pé da letra: o cachorro ouve "vet" e foge tão desesperado que ARRANCA A PORTA do carro e vai surfando nela, de óculos escuros, enquanto o Brian só encara. **Uma escalada só:** a porta (igual ao original, é o que faz o vídeo funcionar), mais o payoff novo: ele passa surfando na frente da loja Adopt Me e a rua inteira de pets para pra olhar.

Parte real: 0–2,9 s do vídeo do amigo (corta no cachorro correndo na rua), com o som original.

| # | Tempo (na versão final) | Plano | Ação | Som | Etapa |
|---|---|---|---|---|---|
| 1 | 2,9–4,3 | Médio frontal do Brian dirigindo | Sorri, segura um copo de milk tea, fala a frase (ver abaixo). "VET CLINIC" atrás | Motor, ambiente de rua, fala | fiel |
| 2 | 4,3–5,5 | Banco de trás, lateral | Cachorro Adopt Me (caramelo, peitoral azul) em pé no banco, orelha levanta, vira a cabeça, olhos enormes | Motor, silêncio de 0,25 s no fim | fiel |
| 3 | 5,5–6,6 | Close no cachorro | Treme, gota de suor, olha pro puxador da porta | Respiração, tremor | fiel |
| 4 | 6,6–8,6 | Plano aberto da rua, câmera ao lado do carro | A porta abre, o cachorro chuta, ela solta e cai; ele pula em cima | Rangido de metal, "clang", scrape | escalada |
| 5 | 8,6–9,4 | Janela do motorista | Brian vira a cabeça, `hollowShock` | Stinger curto | fiel |
| 6 | 9,4–10,8 | Plano aberto lateral | Cachorro surfa na porta, faíscas. Passa pela loja "ADOPT ME PET SHOP" e os pets na calçada viram a cabeça (`amazed`) | Scrape contínuo, "oooh" dos pets | **escalada nova** |
| 7 | 10,8–12,6 | Close do cachorro de frente | Óculos escuros caem no rosto ("ding"), rabo balançando, orelhas ao vento | Ding, scrape | fiel |
| 8 | 12,6–13,0 | Whoosh de faíscas na tela | Transição, mesma ideia do original | Whoosh | transição |
| 9 | 13,0–15,6 | Close no Brian segurado 2,6 s | `deadpanFlat`, depois `smugTongue` | Quase silêncio | **reação final** |

Opção B (outra ideia, é só pedir): depois do deadpan, o Brian fala baixinho "Fine. No vet." e os óculos do cachorro brilham. Dá payoff de fala, custa uma fala a mais de ElevenLabs.

### Easter eggs Adopt Me (rápidos, legíveis na tela)
1. **Cachorro principal = estilo Adopt Me**, mas fofo: caramelo/chihuahua pra casar com o clipe real, peitoral azul igual ao do cachorro real, cabeça grande, olhos enormes, orelhas macias (refazer o `pet_adoptme_dog` que hoje é quadradão).
2. **Loja "ADOPT ME PET SHOP"** na rua, ao lado da "VET CLINIC" (as duas aparecem no mesmo quadro no plano 4/6).
3. **Poção de pet** (rosa/azul) no bolso da porta no lugar da garrafa d'água do clipe real: aparece no plano 3 e cai junto quando a porta sai.
4. **Ovo de pet** pendurado no retrovisor do Brian (usa `prop_steal_egg_tiny` ou `prop_frost_egg`).
5. **Plateia de pets na calçada** (planos 6): coelho, gato ginger e unicórnio (`pet_adoptme_bunny`, `ginger_cat`, `unicorn` já existem em Sculta), todos viram pra olhar.
6. **Brinquedo do cachorro** (osso de pelúcia estilo Adopt Me) no banco de trás, aparece no plano 2. *Entendi "o de brinquedo" como esse brinquedo; se você quis dizer outra coisa, me avisa.*
7. **Placa do carro:** "ADOPT" (leitura rápida no plano 4).

Cuidado com excesso: no máximo 3 easter eggs por plano, nada que tape o cachorro ou a porta.

### Conferência com as 8 regras
1. Total ~15,5 s (parte real 2,9 s + Roblox ~12,6 s). Passou um pouco dos 13–20 s ideais só no fim, ok.
2. Piada entendida em 1–2 s (ouviu "vet", fugiu).
3. Começo fiel (mesma ordem de planos do original).
4. Uma escalada só (a porta voa e o cachorro surfa).
5. Variedade: aberto de rua, close do cachorro, câmera ao lado do carro, reação do Brian.
6. Termina em close do Brian segurado 2,6 s.
7. Brian protagonista, sem cabelo azul (mantém boné e jaqueta roxa com ES).
8. Som real no original, efeitos sincronizados no Roblox, sem texto na tela.

### O que é novo no motor (nada construído ainda)
| Item | Como | Custo |
|---|---|---|
| Carro vermelho com porta destacável + interior de banco vermelho de bolinhas | Sculta (`prop_hatch_car_red` + `prop_car_door_red`), sem GPU | ~200 ms por peça |
| Cachorro Adopt Me fofo v2 | Sculta, refazer o atual (rodada de refinamento) | sem GPU |
| Rua de comércio (Noodles, Pharmacy, Milk Tea, Phone Shop, Vet Clinic, Adopt Me Pet Shop) | Cenário novo `vet_street.blend` com texturas PBR Poly Haven | só monta no Blender depois |
| Poção, ovo no retrovisor, osso de pelúcia, óculos escuros | Sculta, props pequenos | sem GPU |
| Faíscas amarelas | Efeito do compositor (Fog Glow) + partículas | só renderiza com GPU |

Antes de qualquer passagem ao Blender (montar o cenário, animar), eu explico o ganho e peço o seu ok, como combinado.

### Áudio
Ordem: biblioteca `sfx/` primeiro. Falta provavelmente: rangido de porta de metal soltando, scrape de metal com faíscas (loop), ding do óculos, "oooh" da plateia de pets. Fala do Brian (plano 1) com a voz fixa dele de `data/voices.json`. Preço exato com `estimate_only` antes, só gasto depois do seu sim.
Fala sugerida do plano 1 (EN): **"Buddy, today is vet day!"** (PT: "Amigão, hoje é dia de veterinário!").

### Perguntas em aberto (minha recomendação entre parênteses)
1. Cachorro caramelo/chihuahua pra casar com o clipe real? (sim)
2. Fim silencioso igual ao original ou Opção B com fala? (silencioso)
3. Posso incluir os 7 easter eggs ou prefere só 3–4? (todos, mas rápidos)
4. Título EN sugerido: **"He Said 'Vet' and My Dog Ripped the Door Off"**

### Pode ser feito sem GPU enquanto os outros vídeos renderizam
Depois do seu aprovado: construir os props em Sculta, refinar o cachorro (rodadas com preview), escrever `animate_vet_escape.py` (sem rodar), lista de SFX e orçamento de ElevenLabs. Look board e render só quando a GPU estiver livre.
