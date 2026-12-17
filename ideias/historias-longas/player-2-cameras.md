# PLAYER 2 · Câmeras, zoom e animação (Ep. 1)

v1 (15/12/2026). Só planejamento; nada renderizado. Usa só o vocabulário que o motor tem hoje (`fov` por plano, chaves `pos`/`target`/`ease`, `shake`, `roll` fixo, `startAt`, `motionBlur auto`, vinheta, bloom) e marca o que **falta construir**. Complementa [player-2-roteiro-ep1.md](player-2-roteiro-ep1.md).

---

## 1. As 8 regras de câmera do filme

1. **Câmera conta poder.** Quem manda é filmado de baixo, em lente larga; quem sofre é filmado de cima e menor no quadro. A câmera acompanha o placar de poder da história (seção 3).
2. **Lado fixo da tela.** O **Brian fica à esquerda, o Kyle à direita**, sempre, em todo plano de dupla. Só no bloco 8, quando viram aliados, **os dois ficam do mesmo lado**, olhando o chefão. A plateia sente a troca sem ouvir explicação.
3. **Nada de dois de lado com móvel no meio** (regra do dono): *por cima do ombro → close → dupla de frente com o móvel baixo.*
4. **Algo muda a cada 1 a 3 s.** "Muda" = corte, empurrão de câmera, gesto novo, evento de janela, som de acento, multidão. Plano médio ~2 a 2,5 s; ação 1 a 1,5 s; emoção 4 a 8 s **de propósito**.
5. **Todo plano tem empurrão (creep-in 8 a 15%)**, exceto os planos "mortos" do Modo Frio (câmera **imóvel**, simétrica, sem respirar).
6. **Rosto entre 30% e 45% do topo** (legenda a 71% da altura). Rosto nunca atrás de janela do Sistema.
7. **Uma ideia de câmera por bloco** (assinatura): ver seção 4. Quem assiste não precisa saber, mas sente.
8. **Clímax = a câmera para de se mexer um segundo antes.** O silêncio visual faz o golpe seguinte bater mais.

---

## 2. Dicionário de lentes e distâncias

Valores baseados nos "medidos que funcionam" da skill (`catalogue.md`, seção 8) e nas lições. **Confirmar na folha de câmeras (item 8) antes de usar em série.**

| Tipo | `fov` | Distância / altura | Alvo | Uso |
|---|---|---|---|---|
| Geral | 47 a 52 | 25 a 35 / 7 a 10 | grupo | lugares, multidão, chefão |
| Médio | 40 a 44 | 11,5 a 12,5 / 4 a 4,5 | y 3,9 a 4,1 | fala normal |
| Close | 44 (ou 32 com `startAt`) | 7,5 a 8,5 / 4,6 | y 4,6 a 4,8 | reação, piada |
| Extremo close (olhos, número na tela) | 26 a 30 | 5,5 a 6,5 | y 4,8 | virada, revelação |
| Por cima do ombro (OTS) | 38 a 42 | 5 a 6 atrás do ombro / 4,3 | rosto do outro | diálogo 1 a 1 |
| **Poder** (Kyle em cima, ou Brian virando herói) | **55 a 60** (grande-angular) | **baixa**: altura 1,8 a 2,5, olhando para cima, alvo y 5 | rosto | Kyle blocos 1 a 3; Brian bloco 5 |
| **Fraqueza** (Brian no começo) | 38 a 40 (lente "seca") | **alta**: altura 7 a 8, olhando para baixo | rosto | Brian blocos 1 e 2 |
| Plano de dupla (frente) | 44 | 12 a 14, móvel baixo | no meio dos dois | resolução |

**Roll (`roll`) fixo por plano:** usar **2 a 4°** só em "Intimidate", no 0:09 da abertura e no choque do bloco 7. Não usar em outros (se abusar vira mania).

---

## 3. Placar de poder (como a câmera acompanha a história)

| Momento | Brian na tela | Kyle na tela | Lente / ângulo |
|---|---|---|---|
| Bloco 1 | pequeno, cabeça em 38% do topo, ângulo de cima | gigante, de baixo, 55 a 60 | **fraco × forte** |
| Bloco 2 | centro do quadro, mais perto a cada plano | ausente | virando protagonista |
| Bloco 3 | igual ao do Kyle (ambos nível do olho) | ainda de baixo | **disputa** |
| Bloco 4 | de baixo, começa a ser filmado como herói | | treino |
| **Bloco 5** | **de baixo, lente larga** (herói) | **de cima, pequeno** | **inversão total** |
| Bloco 6 | nível do olho, plano seco | nível do olho, cansado, quadro largo e vazio | **solidão** |
| Bloco 7 | **simétrico, imóvel, sem empurrão** | | Modo Frio |
| Bloco 8 (início) | simétricos, tensos | | duelo |
| Bloco 8 (depois do convite) | **os dois no mesmo lado**, câmera **orbita** os dois com luz dourada | | **aliança** |
| Bloco 9 | dupla de frente, nível do olho, quente | | paz |

---

## 4. A assinatura de câmera de cada bloco

| Bloco | Assinatura | Como (motor) |
|---|---|---|
| Abertura | **Relógio como câmera**: o 0:09 está sempre no quadro, e os cortes seguem o ritmo dos segundos | plano de relógio fixo repetido entre planos |
| 1 | **Humilhação em plano fixo seco** (sem empurrão) + o vídeo "Rope Fail" em **tela dividida** | 1 plano de celular em cada humilhação |
| 2 | **Janela como personagem**: a câmera *respeita* a janela e dá a volta nela (paralaxe) | janela ancorada no espaço 3D perto da cabeça |
| 3 | **Câmera lenta com órbita** (a bola passando) + chicote nos cortes da perseguição | congelar pose + órbita (seção 6.2) |
| 4 | **Montagem em 1 a 1,5 s** com corte na batida; mesmo enquadramento do Brian a cada nível, só que mais perto | mesma posição de câmera, `fov` caindo 4 a cada nível |
| 5 | **Câmera de baixo** no Brian e **voo lateral** na corrida | `pos` baixo, alvo para cima, `easeOutCubic` |
| 6 | **Quadro largo e vazio** na mansão; câmera *não se aproxima* até o momento da confissão | só no "flowers" há empurrão |
| 7 | **Imóvel e simétrica**; um único empurrão lento no reflexo sem rosto | sem `creep`, sem `shake` |
| 8 | **Orbit dourado** no convite; geral rápido na luta; **corte de reação do Josh** | `orbit`, `wide`, `close` |
| 9 | **Dupla de frente**, `fov` 44, câmera quente | dois-plano frontal |

---

## 5. O sistema de zoom

| Zoom | Quando | Como | Teto |
|---|---|---|---|
| **Creep-in** | quase todo plano | `pos` 8 a 15% mais perto, `linear` | sempre |
| **Punch-in** | piada, virada | corte para plano da mesma cena, **mesmo instante** (`startAt`), `fov` −12 (47 → 35), +20 a 25% | 1 a cada ~12 s |
| **Smash-in** (revelação) | "PLAYER 1", "Deleted?!", janela do Sistema | geral por 8 quadros e **corte seco** para extremo close (`fov` 26 a 30) + `impact shake` | no máx. 6 no filme |
| **Pull-back** | mostrar lugar ou multidão (mansão, gigante) | começa perto e termina 3 a 7× mais longe a `u 0,45` com `easeOutQuad` | 1 por bloco |
| **Zoom na janela** | cada fala do Sistema importante | empurrão de 12% no plano que mostra a janela, com `pop_soft_in` | toda janela com fala |
| **Chicote (whip)** | troca de cena | whip-out + whip-in com `whoosh_*` | no corte entre lugares |

Regra: **no máximo 1 smash-in a cada 20 s** e nunca dois seguidos. Se tudo é impacto, nada é.

---

## 6. Peças de ação: lista de planos

> Tempos aproximados; `u` é a fração do plano. "Ancorada" = janela presa na cabeça do personagem.

### 6.1 Abertura (0:00 a 0:25, ~14 planos)

| # | s | Plano | Câmera | Nota |
|---|---|---|---|---|
| 1 | 1,0 | Relógio gigante 0:09, quadra azul e vermelha | geral, empurrão lento | batimento cardíaco |
| 2 | 1,2 | Janela azul tremendo | extremo close `fov` 28 | pop |
| 3 | 1,8 | Brian, 1 de vida, ofegante | médio de cima, ângulo fraco | |
| 4 | 1,5 | Kyle, olhos vermelhos | **de baixo, 58** | roll 3° |
| 5 | 1,0 | SYSTEM: "Final Quest..." | zoom na janela | |
| 6 | 1,5 | Kyle: "Nothing personal" | close, `startAt` | |
| 7 | 1,0 | Plateia (rostos, tensos) | geral rápido | |
| 8 | 1,5 | "Any last words?" | OTS do Brian | |
| 9 | 1,8 | Brian: "pizza on Fridays?" | close, punch-in | piada |
| 10 | 1,0 | Relógio 0:05 | extremo close | |
| 11 | 1,5 | "One health point..." | médio, creep | |
| 12 | 2,5 | Brian narrando, sobre imagem congelada | médio, **whip** para o título | |
| 13 | 3,0 | "This is how I got a System" | smash-in | cartão "PLAYER 2" |
| 14 | 1,5 | Whip-out para o passado | whip + `transition` | |

### 6.2 Perseguição (bloco 3, ~2:50 a 3:25, ~22 planos)

| # | s | Plano | Câmera | Nota |
|---|---|---|---|---|
| 1 | 1,5 | Kyle encosta o Brian na parede | OTS Kyle, de baixo | |
| 2 | 1,0 | "Skill: Intimidate" | extremo close, onda vermelha | shake |
| 3 | 1,2 | Janela "−30% STR" | zoom na janela | |
| 4 | 1,0 | Brian foge, corredor | traseira, `runLeaning` | |
| 5 | 1,2 | Armários abrindo em dominó | lateral, geral | chicote |
| 6 | 1,0 | Josh na escada: "Left!" | contra-plongée, grande-angular | |
| 7 | 1,0 | Brian: "That's my right!" | close | piada |
| 8 | 1,2 | Brian desliza sob as mesas | rasteira, altura 1,0 | |
| 9 | 1,0 | Rede com 40 bolas | geral, alto | |
| 10 | 1,5 | Kyle atira as bolas | médio, de baixo | |
| 11 | 1,2 | Brian (ZOOM no rosto) | close, creep | |
| 12 | 1,0 | **Bola 1 a 5 de lado** (cortes de 0,5 s) | vários, shake leve | |
| 13 | 2,5 | **Bolas congeladas no ar, câmera orbita 90° em volta do Brian** | **pose congelada + órbita** | assinatura do bloco |
| 14 | 1,0 | Brian se vira no ar | médio, easeOutCubic | |
| 15 | 1,0 | Brian sobe a parede | lateral | |
| 16 | 1,2 | "Run, NPC! Run!" | close do Kyle, de baixo | |
| 17 | 1,0 | Relógio 0:10 | extremo close | |
| 18 | 1,5 | Brian dá um salto sobre o refeitório | geral, alto | |
| 19 | 1,2 | Bola gigante no ar | contra-plongée | |
| 20 | 1,0 | Brian cai, rola | rasteira | |
| 21 | 1,0 | Relógio 0:03 | extremo close | |
| 22 | 1,5 | Kyle atira, bola dourada | smash-in | **corte do Short 3** |

*Congelar + orbitar* usa só o que o motor já tem (pose parada + câmera girando). Câmera lenta de verdade (remapear tempo) **não existe**: se quisermos, é item novo.

### 6.3 Corrida (bloco 5, ~4:55 a 5:15, ~14 planos)

| # | s | Plano | Câmera |
|---|---|---|---|
| 1 | 1,2 | Pé do Kyle no corredor | rasteira |
| 2 | 1,0 | Brian salta | lateral |
| 3 | 1,2 | Kyle de cara no espaguete | close, `impact shake` |
| 4 | 1,5 | Multidão com celulares | geral, empurrão |
| 5 | 1,0 | "Gate to gate!" | close do Kyle, de baixo |
| 6 | 1,0 | Dois nas marcas | dupla de frente, plano baixo |
| 7 | 0,8 | **Brian: "Overclock"** (olhos azuis) | extremo close |
| 8 | 1,0 | Início da corrida | lateral, voo paralelo |
| 9 | 1,0 | Folhas e vento | geral, alto |
| 10 | 1,0 | Maya narrando | close, tela viva |
| 11 | 1,0 | Kyle ofegando | OTS |
| 12 | 1,2 | Brian cruza o portão | frontal, rasteira |
| 13 | 1,5 | Kyle bate no chão | lateral, `impact shake` |
| 14 | 3,0 | **Silêncio visual:** câmera orbita o Brian, escola aplaudindo | órbita 20°, `easeInOutSine` |

### 6.4 Modo Frio (bloco 7, planos "mortos")

| # | s | Plano | Câmera |
|---|---|---|---|
| 1 | 3,0 | Close do rosto sem expressão (face `blank`) | **imóvel**, simétrico, `fov` 40 |
| 2 | 2,0 | Josh cai nos colchonetes | geral, **sem** empurrão |
| 3 | 1,5 | Choque (`glass_rattle`) | extremo close nos olhos |
| 4 | **4,0** | **Silêncio total**: reflexo na vitrine, sem rosto | **o único empurrão lento do bloco** |
| 5 | 1,5 | Aba BOND piscando, nome JOSH verde | extremo close |
| 6 | 1,0 | Brian a fecha | médio |

### 6.5 Chefão (bloco 8, 7:25 a 8:45, ~40 planos)

| Trecho | Planos | Câmera |
|---|---|---|
| Repetição da abertura (0:09) | os planos 1 a 7 da seção 6.1, **idênticos** | **mesmo** `pos`, `fov`, `roll` (o público reconhece) |
| A luta (3 s de "antes") | 3 planos: bola, desvio, queda, sem som | geral → médio → close |
| Brian vê o Josh | 2 planos | OTS Brian → Josh na arquibancada, `fov` 36 |
| Olhos do Brian voltam | extremo close, face de `blank` para `welling` | **imóvel**, depois empurrão |
| Aba BOND abre | 3 planos | zoom na janela + orbit |
| Convite ao Kyle | 4 planos (OTS, close, close, dupla) | OTS alternando |
| Janelas se fundem em dourado | 2 planos | smash-in + `impact shake`, **o único** do trecho |
| **The Trial surge** | 3 planos | pull-back 7× do gigante de janelas |
| Luta em grupo | ~16 planos de 1 a 1,5 s | geral, médio, close; **sempre os dois do mesmo lado** |
| Best Friends (piada) | 3 planos de 2 s | close Kyle → close Brian → médio |
| Golpe final | 4 planos | órbita dourada, **1 s de silêncio**, estouro |

---

## 7. Animação e atuação: o plano

Princípios (do dono e das lições): **rosto nunca parado**, boca segue a fala (`talk`), olhos olham as coisas (`look`), expressão muda **na palavra certa**, quem anda percorre o chão (`to`/`path`), a câmera acompanha. **Mão perto da lente: malha lisa (`povHand`).**

### 7.1 Rostos (nomes do motor) por momento

| Momento | Brian | Kyle |
|---|---|---|
| Humilhação | `nervous`, `deadpan`, `embarrassed` | `smug`, `cocky` |
| Sistema chega | `surprised`, `amazed` | |
| Choque elétrico | `scream`, `terror` | |
| Kyle é Jogador | `fright`, `worried` | `smug`, `laughChevron` |
| Vitória (corrida) | `confident`, `bigHappy` | `terror`, `noScream` |
| Custo / mansão | `worried`, `sad` | `sad`, `doneStare` |
| **Modo Frio** | **`blank`** (boca em linha, olhos círculo) | |
| Volta do Brian | `welling` → `determined` | `trembling` → `crying`→`bigHappy` |
| Final | `bigHappy`, `playful` | `embarrassed`, `deadpan` (Best Friends) |

### 7.2 Gestos (do catálogo) e novos

| Ação | Existe? | Observação |
|---|---|---|
| andar, correr, empurrar, apontar, dar de ombros, susto, mãos nos quadris, `castForward` (arremesso), `cheerLoop`, `scared`, `sadSlump`, `laughBelly`, `facepalm` | ✅ | usar do `acting.ts` |
| **Flexão (push-up)** + colapso | ❌ novo | bloco 2 |
| **Choque elétrico** (cabelo arrepiado, faíscas) | ❌ novo (efeito) | bloco 2 |
| **Escalada de corda**, bater o sino | ❌ novo | bloco 5 |
| **Corrida Overclock** (inclinação, mancha) | parcial (`runLeaning` + `motionBlur` + efeito de rastro) | blocos 4, 5, 7 |
| **Desvio de bola**, salto na parede | ❌ novo | bloco 3 |
| **Empurrão que faz voar** (Josh) | parcial (`slipFall`/`sitFloor`) | bloco 7 |
| **Punhos que batem** (Brian × Kyle), **abraço** | ❌ novo | bloco 9 |
| Rosto "em branco" | ✅ (`blank`) | confirmar o desenho em folha |

### 7.3 O que o dono precisa ver, em folha, **antes** do storyboard (rodadas de refinamento)

1. **Janela do Sistema** (azul, vidro, XP, números, janela vermelha, aba BOND cinza, dourada, glitch): o item mais importante.
2. **Brian em Modo Frio** (a face `blank` funciona ou parece defeito?).
3. **Olhos brilhando** azul/vermelho.
4. **Ginásio** (quadra com linhas que brilham) e **mansão do Kyle** (mesa de 20 cadeiras).
5. **The Trial** (gigante de janelas) e o **golpe dourado**.
6. **Câmeras**: folha com os 8 tipos de lente da seção 2 sobre o Brian e o Kyle, para o dono confirmar a "sensação de poder".

---

## 8. O que falta construir no motor (e se existe)

| Item | Motor hoje | Plano |
|---|---|---|
| Janela do Sistema no espaço 3D + camada de tela | **não existe** (só texto) | construir; refinar em rodadas |
| **Câmera lenta** (remapear tempo) | **não existe** | usar *congelar + órbita*; avaliar remapeamento |
| **Glitch** do Sistema (divisão de cor/linhas) | **não existe** ("sem aberração cromática", dito no código) | só nos planos do Sistema; avaliar |
| Profundidade de campo | **não existe** | pular; usar lente e distância |
| `roll` | ✅ (fixo por plano) | usar em 3 planos |
| Vinheta | ✅ | usar em cheio no Modo Frio |
| `startAt`, orbit, whip, shake, `motionBlur` | ✅ | |

---

## 9. Câmera dos Shorts em pé (9:16, **renderizados à parte**)

- Mesmo plano de ação, **outra câmera**: `fov` 8 a 12 menor (mais fechado), um personagem por quadro.
- **Dupla vira alternância de close** (não cabe dois lado a lado).
- **Rosto na parte de cima (até 45%)**, legenda a 71%. Janela do Sistema no **terço superior**, empilhada.
- O 1º quadro **já é ação** (nunca fade, nunca logo). Texto grande de até 6 palavras nos primeiros 0,3 s.
- Cada Short termina **num plano mais fechado** que o anterior (o corte "pesa").
- O clímax (PEAK) sempre cai com `smash-in` + hit de música e **1 quadro de silêncio** antes.

---

## 10. Verificação de câmera (antes de entregar)

- Render de quadros a **15% e 85%** de cada plano com movimento (câmera ou ator).
- Tabela de duração: nenhum plano acima de 3,5 s sem mudança; nenhuma sequência de 5 planos iguais.
- Rosto dentro de 30 a 45%; legenda sem cobrir rosto; nenhum personagem atravessando outro, objeto ou parede.
- Lado fixo da tela (Brian à esquerda, Kyle à direita) conferido plano a plano, com a exceção do bloco 8.
- `glitch_check.py` no arquivo final; qualquer suspeita confirmada renderizando o quadro sozinho.
- Só afirmo que algo está bom se eu **vi o arquivo renderizado** ou li um número que um script imprimiu.
