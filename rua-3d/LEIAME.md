# Rua de Bairro (jogo 3D)

Jogo em terceira pessoa num bairro brasileiro inteiro: Setvalley 1, 2 e 3, com 73 quadras. Fica separado do jogo 2D da raiz.

- `public/`: o jogo pronto. Abra com um servidor local, por exemplo `npx serve public`.
- `src/`: código do jogo (three.js). Para gerar `public/game.js`: `npm install` e `npx esbuild src/game.js --bundle --format=esm --minify --outfile=public/game.js`.
- `ferramentas/`: scripts Python que constroem o bairro, calculam a luz no Blender e montam o personagem.
- `LICENCAS.md`: origem e licença dos modelos e texturas.
