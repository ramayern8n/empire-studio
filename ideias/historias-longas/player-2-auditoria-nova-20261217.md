# PLAYER 2 · Ep. 1 — Auditoria de retomada e plano de produção (17/12/2026)

Base lida: `ESTADO-ATUAL-PROJETOS.md`, playbook Cinema 2.5, bíblia v2, roteiro v4, `revisao-astra/{roteiro-v4.1-proposta,pesquisa-vidiq}.md`, `docs/continuidade.md` do Astra, pranchas `ep1_review_sheet_*`/`half1_board_sheet_v3`, `lineup.png`, o estudo de 40 s (`Player-2-40s-abertura.mp4`) e os scripts `direct.py`, `fans.py`, `assemble.py`, `continuar.ps1`. Nada foi alterado, renderizado ou gasto (zero créditos).

## 1. Estado real (verificado)

| Item | Achado |
|---|---|
| Abertura do Astra | **É uma montagem de estudo**, não animação final. `cut/` tem só 4 quadros (0100, 0308, 0321, 0345). O estudo repete quadros-chave de pranchas/rushes (800×450 reescalados para 1280×720) + HUD animado + 8 áudios. Qualidade de arte e luz já superior às pranchas v3 dos blocos. |
| Render da abertura | `time.txt`: ~9–10 s/quadro a 1280×720, 6 spp, Cycles (1º quadro 44 s por compilar). 1058 quadros ≈ **3 h só em 720p de revisão**; o final 1080p custa ~2,2× mais. |
| GPU agora | **Ocupada por outros 3 renders Blender** (`speed_tea_prank`, `speed_door_slam`, `speed_foam_cups`; RTX 4060 a 77 %, 5,6/8 GB de VRAM). Um 4º render do PLAYER 2 em paralelo atrasa todos e arrisca falta de VRAM. Não mexi nesses processos. |
| Figurantes flutuando | Causa raiz achada: `scripts/upgrade_player2_sets_v5.py` (linha ~193) cria caixas `FixWristBridge`/`FixKneeCap`/`FixAnkleBridge` presas às juntas. Varredura de todos os `.blend` de `sets/` e `cast/`: **só `school_gym.blend` tem (20 + 20 + 20 peças)**. Os 9 principais, 19 virais, 11 figurantes e os outros cenários estão limpos. Atinge B3, B7, B8 e B9 (ginásio) se o set antigo for usado. O Astra já corrigiu só na cópia local (`local_stands.blend`, bake sem `Fix*`). |
| Blocos B1–B9 | Base v3 (pranchas boas, mas planos mais "de prancha": cenários limpos demais, B8 com chefe quase silhueta, B9 cozinha plana). **Falta aplicar a v4**: Speed + CaseOh (B1), Cristiano/Cervo/Coruja/Byte (B4), Speed/Byte (B5, B7), cameos B8, Coruja B9. |
| Duração | Planejado 9:05–9:30, tabela v4 chega a 10:15, blocos antigos somam 10:26 sem abertura. **A duração real só se sabe depois de medir os 154 WAV.** |
| Vozes | Pendentes: Speed (4 falas), Cristiano (2 + "SIIIUUU!"), MrBeast (1), Erik (há `v137_erik.wav` antigo). Cota ElevenLabs é compartilhada com os jogos. |

## 2. Problemas a corrigir na abertura (ordem de impacto)

1. **Animar de verdade**: trocar a "prancha mantida" por movimento real nos 1058 quadros (`direct.py` já tem a coreografia; falta render e revisão). Sem isso a abertura não pode ser aprovada.
2. **Continuidade com B8**: Josh precisa estar na arquibancada no assento exato que B8 revisita (hoje o estudo não deixa isso verificável); Byte no bolso só aparece em B7/B8, não plantar antes. Brian olha "para alguém atrás de Kyle" no 0:12 — o contraplano tem que existir no B8.
3. **Dois relógios (00:09 e 00:05) e "AIM • CLOCK HELD"**: o espectador pode achar erro. Decidir com a proposta v4.1 (pausa de mira) ou simplificar para um relógio.
4. **Duração 40 s vs 30 s da v4**: confirmar com o fim da narração `v08`.
5. **Verificação pendente no render final**: mãos × objetos (bola), pés no piso (Brian travado em `z=.005`, ok), joelhos/tornozelos dos 18 figurantes em close, lip-sync 3 estágios sobre os 8 WAV, piscadas e `enable_hair_motion`.
6. **Motor**: Cycles 6 spp com `use_compositing=False` (desliga Bloom/aberração do playbook). Para o final: Cycles só nos planos hero (sapato, bola, close do Brian) e EEVEE Raytracing no resto, com `setup_cinema_compositor()` ligado — testar 1 quadro lado a lado antes de comprometer horas de GPU.

## 3. Plano por fases (cada fase fecha com 1 prancha única + vídeo de revisão)

| Fase | Entrega | Precisa de |
|---|---|---|
| F0 | Limpar `school_gym` (cópia nova, original intacto): remover `Fix*`, bake limpo das arquibancadas, teste de 1 quadro | nada (GPU leve) |
| F1 | **Abertura animada** 1280×720 revisão → aprovação → 1920×1080 final; mostrar antes/depois | GPU livre (~3–4 h) |
| F2 | Roteiro **v4.1** fechado (partes aprovadas) + mapa de pistas para a segunda assistida | seu OK no roteiro |
| F3 | Blocos na ordem das dependências: ginásio (B3, B8, B7) → corredor/refeitório (B1, B5) → pátio/bosque (B2, B4) → mansão (B6) → casa/refeitório (B9). Cada bloco: look board → animação → render → revisão | vozes + créditos aprovados |
| F4 | Mix estéreo por bloco (SFX locais primeiro, síntese NumPy, ElevenLabs só com orçamento) | orçamento + "sim" |
| F5 | 9 Shorts: câmera 9:16 própria nos planos de gancho/clímax sobre a mesma animação, edição e efeitos próprios | blocos aprovados |

Estimativa de GPU (RTX 4060, sem concorrência): abertura ~3–4 h; ~9 min restantes em EEVEE + Cycles hero ≈ 4–6 h; Shorts verticais ≈ +30–40 %. Ou seja, **várias noites de render**, não uma sessão.

## 4. Decisões do dono antes de gastar GPU/créditos

1. Aprovar (ou ajustar) a **v4.1** do Astra: pausa de mira + TIMEOUT, tênis sumindo, crédito de XP em 24 h, B8 com o convite antes do chefe.
2. Rodar o render da abertura **agora** junto com os 3 renders do Speed, ou **esperar a GPU livre**.
3. Cotação ElevenLabs para Speed, Cristiano e MrBeast (só `estimate_only`, nada gerado até o "sim").
