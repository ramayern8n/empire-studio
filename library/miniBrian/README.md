# Mini Brian

Visual aprovado pelo usuário em 12/12/2026 para o Brian bebê ou criança. Reutilizar a mesma versão nos dois estúdios. Não substituir o Brian adulto.

Em uma cena Three.js de `projects/<video>/`, usar diretamente no navegador com o Three do estúdio.

```ts
import {miniBrian, miniPoses} from "../../library/miniBrian";
const brian = miniBrian();
scene.add(brian.root);
brian.pose(miniPoses.tuck);
```

Criar uma vez por personagem e chamar `pose` a cada quadro. Para virar o olhar, usar por exemplo `brian.pose({...miniPoses.shock, look:[0,-0.026]})`. Ângulos da pose em graus. Origem nos pés, frente em +Z. Altura aproximada de 2,9 unidades com boné. A pose de colo precisa de apoio e altura na cena.

| Pose | Uso |
|---|---|
| `smile` | Olhos brilhantes e sorriso pequeno |
| `peek` | Espiando com medo |
| `rest` | Em pé |
| `grin` | Sorrindo de lado |
| `tuck` | Pés encolhidos no colo |
| `sad` | Triste |
| `cry` | Chorando |
| `shock` | Espantado, olhos para cima |

O módulo pronto está em `index.js`, com tipos em `index.d.ts`. Usa somente Three.js e o navegador. Inclui as partes do avatar, o figurino e as expressões da versão aprovada. Para transferir, copiar a pasta da biblioteca inteira. Referências em [nove vistas](poses.png) e [giro](giro.mp4). Fonte editável no Astra em `library/miniBrian/model.ts`. O identificador de catálogo é `characterVariant:miniBrian`. Usar o módulo acima para preservar as proporções e articulações.
