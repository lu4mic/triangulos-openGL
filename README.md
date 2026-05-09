# Atividade Vivencial 1 - Triangulos por Clique

Implementacao da atividade de Processamento Grafico: criar triangulos a partir de cliques do mouse usando OpenGL moderno.

## Requisitos

- Cada clique esquerdo na janela cria exatamente 1 vertice.
- A cada 3 vertices criados, o programa forma 1 triangulo.
- Cada novo triangulo recebe uma cor diferente.
- O programa usa OpenGL 3.3 Core, shaders GLSL, VAO, VBO e projecao ortografica.
- A janela usa coordenadas em pixels, entao a posicao do clique corresponde diretamente ao espaco do mundo.

## Estrutura

- inicializacao com GLFW;
- shaders de vertice e fragmento;
- VAO para definir o layout dos atributos;
- VBO para enviar posicoes e cores dos vertices para a GPU;
- callback de mouse para capturar cliques.

## Controles

- Clique esquerdo: adiciona 1 vertice.
- `R`: limpa todos os triangulos e vertices pendentes.
- `ESC`: fecha a janela.

O titulo da janela mostra a quantidade de triangulos criados e quantos vertices pendentes existem para o proximo triangulo.

## Como executar com Poetry

```bash
poetry install
poetry run python main.py
```

## Observacao sobre ambiente OpenGL

A dica indicada pelo professor para executar OpenGL nas maquinas do laboratorio ajuda a preparar compilador, CMake, Git e VSCode no Windows:

https://github.com/guilhermechagaskurtz/CGCCHibrido/blob/main/tutorial_vivenciais.md

Esta entrega, porem, segue o padrao Python/PyOpenGL ja usado neste repositorio. Assim, alem do suporte OpenGL/driver grafico funcionando na maquina, basta ter Python e Poetry instalados para rodar os comandos acima.

## Passo a passo de teste

1. Rode `poetry install`.
2. Execute `poetry run python main.py`.
3. Clique uma vez e confirme que aparece 1 ponto pendente.
4. Clique mais uma vez e confirme que aparecem 2 pontos pendentes.
5. Clique pela terceira vez e confirme que os pontos viram 1 triangulo.
6. Clique mais 3 vezes e confirme que um segundo triangulo aparece com outra cor.
7. Pressione `R` e confirme que a cena fica limpa.
8. Pressione `ESC` e confirme que a janela fecha sem erro.
