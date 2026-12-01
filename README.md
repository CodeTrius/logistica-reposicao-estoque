# Reposição de estoque

Quantas unidades deixam de ser atendidas quando muda o prazo do fornecedor?

[Abrir painel](https://codetrius.github.io/logistica-reposicao-estoque/)

## Dados e método

Os dez produtos são os mais vendidos da categoria no primeiro trimestre de 2018, entre pedidos entregues. Cada linha de item conta uma unidade. O segundo trimestre é reservado à avaliação. A demanda real pode incluir vendas perdidas que a base não observa.

A média diária do primeiro trimestre define o estoque inicial e alvo de cada produto: a demanda esperada durante o prazo do fornecedor mais sete dias, arredondada para cima. O ponto de pedido cobre apenas o prazo do fornecedor. A política semanal revisa a posição a cada sete dias; a política por saldo revisa diariamente. Ambas completam o alvo descontando o saldo e as encomendas em trânsito. Recebimentos entram antes das vendas. Demanda sem saldo é perdida. O estoque médio usa o saldo ao fim de cada dia.

**Resultado.** Para 76 unidades observadas no trimestre de avaliação e prazo de sete dias, a política semanal perdeu 19 unidades e a revisão por saldo perdeu 16. O painel detalha a contrapartida em estoque médio por produto. Mudar o prazo também altera o estoque inicial; compare as duas regras dentro do mesmo prazo.

## Reprodução

~~~sh
python -m pip install pandas
python preparar.py brazilian-ecommerce.zip
python -m http.server 8000 --directory docs
~~~

Abra http://localhost:8000 no navegador.

## Fontes

[Olist, Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Os agregados derivados são compartilhados sob [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
