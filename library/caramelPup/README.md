# Caramel Pup

Filhote caramelo de coleira turquesa aprovado em 12/12/2026. [Nove vistas](poses.png) e [giro](giro.mp4).

Em uma cena Three.js do estúdio em `projects/<video>/`, criar uma vez e atualizar a pose a cada quadro.

```ts
import {puppy, puppyPoses} from "../../library/caramelPup";
const dog = puppy(scene);
dog.pose({...puppyPoses[4], tail: Math.sin(frame * 0.23)});
```

Poses de 0 a 8 na ordem da folha. A vista lateral e a traseira usam giro da raiz. A pose 4 levanta a pata e a 5 senta. Origem nos pés, frente em +Z, altura de cerca de uma unidade. Rotações em radianos. `left` e `right` são centros das patas dianteiras no espaço local. `sit`, `blink`, `open` e `tongue` vão de 0 a 1. Usar o módulo pronto com Three.js, sem carregar outros projetos.
