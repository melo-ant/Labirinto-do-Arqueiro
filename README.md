# Labirinto do Arqueiro
![Status](https://img.shields.io/badge/Status-Working-green)

Autor : Antônio Melo

Um jogo de aventura roguelike em 2D desenvolvido com a biblioteca Pygame Zero. O jogo apresenta uma jogabilidade envolvente onde o herói, um jovem arqueiro, deve explorar uma masmorra perigosa para encontrar três chaves douradas e escapar.

## Funcionalidades Principais

* **Menu Completo:** Um menu inicial intuitivo com botões para iniciar o jogo, ajustar as configurações de som e sair.

* **Mecânica de Combate:** O herói pode carregar e disparar flechas com o arco. As flechas são projetadas para se moverem de forma realista e interagem com paredes e inimigos.

* **Inimigos Inteligentes:** Os inimigos (Orcs) patrulham a masmorra, buscam o herói e o atacam. Eles usam um algoritmo de busca de caminho (BFS) para navegar pelo labirinto.

* **Animação de Sprites:** Tanto o herói quanto os inimigos possuem um conjunto de animações fluidas para diferentes estados, incluindo caminhar, ficar parado, sofrer dano, atacar e morrer, tornando a experiência visual mais rica.

* **Sons e Música:** O jogo inclui música de fundo e efeitos sonoros para as principais ações, como atirar flechas, atacar e coletar itens. É possível ligar ou desligar os sons pelo menu.

* **Sistema de Vida e Inventário:** O herói tem uma barra de vida e um inventário para coletar as chaves necessárias para a vitória.

## Tecnologias Utilizadas

Este projeto foi construído utilizando as seguintes bibliotecas, em conformidade com as restrições de desenvolvimento:

* **Pygame Zero:** A biblioteca principal para a criação do jogo.

* **Python `math` e `random`:** Módulos padrão para cálculos matemáticos e geração de números aleatórios.

## Como Executar o Projeto

Para rodar o jogo, siga estas instruções:

1.  Certifique-se de ter o Python instalado.

2.  **Recomendado:** Crie um ambiente virtual para o projeto: `python -m venv venv` e ative-o:

    * No Windows: `venv\Scripts\activate`

    * No macOS/Linux: `source venv/bin/activate`

3.  Instale as dependências do projeto usando o arquivo `requirements.txt`:
    `pip install -r requirements.txt`

4.  Execute o arquivo principal do jogo:
    `python main.py`

## Sobre o Código

Este projeto foi desenvolvido de forma independente, seguindo rigorosamente os requisitos de um teste para tutores. O código está em total conformidade com o padrão de estilo **PEP 8**, garantindo legibilidade e manutenção. As classes foram criadas para organizar a lógica do jogo de forma clara e eficiente, sem a utilização de bibliotecas externas não autorizadas.