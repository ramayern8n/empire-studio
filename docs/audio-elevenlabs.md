# Áudio com ElevenLabs (guia único para Claude e GPT)

## Idioma: tudo em inglês
O canal é para o público de língua inglesa. Tudo o que é nosso sai em inglês: falas, reações, narração, texto na tela, títulos e hashtags. O clipe real pode ser em português ou outra língua: o som original dele fica como está. A conversa com o usuário é em português; no roteiro, mostre cada fala em inglês com a tradução ao lado.

## Quando usar
Nem sempre, nem nunca: só quando fizer sentido. A pergunta antes de cada som: **"sem o ElevenLabs, este momento perde alguma coisa?"** Se não perde, não gere.

**Vale a pena** (no teste do sorvete ficou muito melhor que o som sintetizado):
- Reação de voz do personagem: grito, choro, "huh?", "mmm", "nooo", "wheee", risada.
- O som que carrega a piada (o mergulho, a lambida, o susto) quando a biblioteca soa fraca.
- Uma fala curta, quando a piada depende das palavras.
- A narração de um vídeo de história, se o usuário quiser.

**Não vale a pena:**
- Pop, clique, whoosh, riser, transição e sons comuns: a biblioteca `sfx/` já tem.
- Um som que já foi gerado antes e está em `sfx/`.
- Encher todo plano de efeito. O silêncio antes do grande momento também conta.
- Fala explicando o que já se vê na imagem.

**Ordem:** biblioteca `sfx/` (ver `sfx/usage.md`), depois síntese no código, depois ElevenLabs.

**Quando gerar:** só depois que os planos e os tempos estiverem prontos, para não pagar por um som que vai ser jogado fora. Faça a lista de todos os sons que faltam, com o custo total, e peça um "sim" só.

No Funny Remix a parte Roblox continua sem narração por padrão. Fala com palavras entra proposta no roteiro e aprovada; reação sem palavras entra na lista de sons.

## Dinheiro: só os créditos do plano
- Use o conector oficial do ElevenLabs (login na conta, sem chave de API). Nunca crie nem peça chave de API.
- Nunca compre créditos, nunca ligue "Auto Top Up" nem "usage-based billing". Se os créditos acabarem, pare e avise.
- **Voz** e **efeito sonoro**; **música** só como na seção "Música" abaixo. Imagem e vídeo do ElevenLabs gastam muito: só se o usuário pedir.

## Antes de cada geração
1. Veja o saldo (`account_get_usage`). Se a ferramenta negar o acesso, avise o usuário para reconectar o conector.
2. Orce sem gastar: a mesma chamada com `estimate_only: true`.
3. Diga o que vai gerar, quantos créditos custa e que vai baixar o arquivo. Espere o "sim".
4. Gere **1 versão** (`generations_count: 1`; o padrão do conector é 2 e cobra em dobro). Só gere mais se o usuário quiser escolher.
5. Nunca repita a chamada para "tentar de novo" sem avisar: cobra outra vez.
6. Um vídeo costuma precisar de uns 200 a 300 créditos (o do sorvete, com 13 sons, gastou 207). Teto de 500 num vídeo curto; para passar disso, pergunte de novo. Um vídeo longo de história gastou cerca de 900 de voz e 450 de música.
7. O usuário ganha cerca de 30 mil créditos por mês e usa os mesmos nos jogos: gaste só quando for bom e necessário. Com saldo abaixo de 5.000, avise antes de gastar com vídeo.

Preços medidos por orçamento em 12/12/2026, com o desconto de lançamento do conector (50%): fala ≈ 0,5 crédito por caractere (frase de 62 caracteres = 32,5); um efeito sonoro = 25. O desconto é temporário, então orce sempre.

## Vozes fixas
- A única fonte é `data/voices.json`. Personagem principal fala sempre com o mesmo `voice_id`, nos dois agentes.
- Só gere fala se `approved` for `true`. Se não for, peça ao usuário para escolher e, depois do ok, grave `voice_id`, `voice_name` e `approved: true` nesse arquivo.
- **Cuidado:** a voz chamada "Brian" no ElevenLabs é de um homem adulto. Não é o nosso Brian.
- Modelo `eleven_v4`, texto em inglês. Dá para dirigir a emoção com marcas como `[excited]`, `[gasps]`, `[whispering]`.
- Se uma voz aprovada sumir da biblioteca, avise. Não troque sozinho.
- Personagem novo ou figurante que precise falar: proponha 2 ou 3 vozes, o usuário escolhe, e entra no `voices.json`.

## Efeitos sonoros
- Modelo `eleven_text_to_sound_v2` (no Claude: `creative_generate_in_flow` com `node_type: "sfx"`).
- Descreva em inglês o som, o material e o tempo: "cartoon balloon stretching and squeaking, then a loud pop".
- Guarde para nunca pagar duas vezes: `ffmpeg -i baixado.mp3 -ac 1 -ar 48000 sfx/gen_<nome>.wav`, e acrescente a linha em `sfx/usage.md` com o prompt usado. Procure ali antes de gerar.

## Falas na mixagem
- Reação de voz (grito, "huh?") também é fala: usa a voz fixa do personagem.
- O link do áudio vem no resultado da geração; baixe o mp3 e converta.
- Guarde em `sfx/voz/<personagem>_<frase-curta>.wav` (mesmo comando do ffmpeg) e carregue com `m.load("voz/<nome>")`. Assim dá para reusar no próximo vídeo sem pagar de novo.
- A boca de quem fala precisa mexer (`talk` no ator, ou faces alternadas como em `docs/catalogue.md`).
- Durante a fala, baixe o fundo uns 10 dB. A fala é o som mais alto do trecho.
- Depois de mixar, confira o volume. Quem não consegue ouvir a mixagem pede para o usuário ouvir.

## Vídeo final
Depois que o usuário aprovar, salve a versão final com:
```
python scripts/save_final.py <video.mp4> "Nome do video" --social textos.json
```
Ele copia para `Videos finais` (ao lado da pasta do estúdio) e atualiza a lista de títulos. O original continua em `out/`.

## Música (regras do usuário, 13/12/2026)

- Vídeo longo leva música **só nas cenas que pedem** (ação, suspense, momento emocionante, final), baixinha (uns 12 dB abaixo da voz, abaixando mais durante a fala) e **nunca do começo ao fim**. A música tem que combinar com o que está acontecendo.
- Uma versão só, com música. Não faça nem mande cópia sem música.
- **Reaproveitar sempre que der (regra do dono, 14/12/2026).** Música, sons e reações de voz: antes de gerar qualquer coisa, procure nas faixas de `projects/*/audio/music/` (e em `music/`, quando existir), em `sfx/` e em `sfx/voz/`, e reuse o que combinar com o clima da cena. Gere novo só o que faltar de verdade, e guarde o arquivo para os próximos vídeos. No vídeo longo, a música pode trocar quando o clima muda (por exemplo, quando entra a ação), sem repetir a mesma faixa demais no mesmo vídeo.
- Faixas que já existem (vídeo da sopa, em `projects/grandma-soup/audio/music/`): `action.mp3` (30 s, perseguição de desenho, alegre e rápida), `suspense.mp3` (10 s, suspense cômico que cresce), `piano.mp3` (14 s, piano calmo e um pouco triste, pedido de desculpa), `happy.mp3` (8 s, final alegre com ukulele e assobio).
- Música nova: ElevenLabs (`eleven_music_v2_5`, instrumental, na duração da cena), com custo informado e "sim" antes. Cobrou 7,5 créditos por segundo em 13/12/2026.
- Não use música que exija crédito na descrição (o usuário não quer). No plano Starter, a música do ElevenLabs não exige.
