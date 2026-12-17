---
name: sculta
description: Modelagem 3D de jogos com Sculta local. Use para casas, construções, acessórios, máquinas, peças modulares, prévias e GLB. Passagem ao Blender só com autorização.
---

# Sculta para jogos

Para modelos 3D novos dos jogos, prefira Sculta (skill `sculta`). Se a peça atender ao pedido, entregue direto e diga em uma frase por que dispensa Blender. Antes de qualquer passagem ao Blender, inclusive via `.blend`, script, MCP ou teste, explique a limitação concreta, o ganho esperado e a alternativa sem Blender. Pergunte ao dono e aguarde o sim para essa etapa, salvo se ele já a pediu explicitamente. Nunca faça acabamento, texturas, otimização ou animação no Blender por rotina.

- Leia os limites do jogo. Verifique escala, pivô, encaixes, materiais e orçamento de triângulos. Uma casa simples estática com cores sólidas pode ser entregue em GLB. Se faltar algo, tente primeiro uma correção simples no Sculta. Não abra o Blender para revisar.
- Use o MCP `sculta`, em sessão limpa, com caminhos absolutos novos dentro do projeto. No Windows, a pasta de jogos permitida pelo servidor é `~/Documents/RobloxProjetos`. O MCP não pode iniciar subprocessos. Para outro diretório de projeto ou sessão sem MCP, use `sculta.cmd` no terminal com as permissões do projeto.
- Consulte `sculta.cmd spec` ou `inspect` por tópico, sem carregar a documentação inteira. Escreva um arquivo de texto `.sculta` reutilizável. Z para cima, metros por padrão. Agrupe operações em `eval` com `strict:true`, `scene:true` e `out` contendo GLB e uma prévia PNG pequena. Use nomes distintos para as peças. Sem `scene`, só a última peça é exportada. Evite misturar cenas de projetos diferentes.
- Alternativa PowerShell em pasta de saída nova, com o arquivo de origem já preparado

```powershell
Get-Content -Raw -Encoding UTF8 .\modelo.sculta | sculta.cmd eval --strict --scene --out modelo.glb --render previa.png
```

- Confira a prévia e o GLB, dimensões e geometria (`WT=ok`, `NM=0`). Use `inspect` pontual em dúvidas. Não confunda um GLB válido com um teste dentro do jogo. Preserve originais. Sem upload, publicação, gasto ou alteração de cenas alheias.
- Se a passagem ao Blender for autorizada, use uma cópia do GLB e siga `~/.agents/blender-hub/SHARED_WORKFLOW.md` e `blender-core` para o escopo aprovado. Não converta por padrão.
