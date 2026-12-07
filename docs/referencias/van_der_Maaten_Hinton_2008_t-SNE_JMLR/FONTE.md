# van der Maaten e Hinton (2008): visualização de dados com o t-SNE

> **Esta pasta não tem o PDF.** O artigo é de acesso aberto no site da revista (endereço abaixo). O PDF foi baixado e lido, mas a cópia não foi guardada aqui; o SHA-256 do arquivo lido está registrado abaixo para conferência.

## Identificação

| Campo | Informação |
|---|---|
| Título | Visualizing Data using t-SNE |
| Autores | Laurens van der Maaten (Tilburg University); Geoffrey Hinton (University of Toronto) |
| Revista | Journal of Machine Learning Research, v. 9, p. 2579–2605 |
| Ano | 2008 (submetido em 5/08, revisado em 9/08, publicado em 11/08, segundo o cabeçalho do PDF) |
| DOI | Não consta no PDF |
| Tipo | Artigo científico revisado por pares, em inglês |

## De onde veio

| Campo | Informação |
|---|---|
| Endereço do arquivo | <https://www.jmlr.org/papers/volume9/vandermaaten08a/vandermaaten08a.pdf> |
| Data do download | 07/12/2026 |
| O que foi lido | O texto completo (PDF da revista). |

## Arquivo lido (não guardado nesta pasta)

| Campo | Informação |
|---|---|
| Nome | `vandermaaten08a.pdf` |
| Tamanho | 3 716 712 bytes (27 páginas, p. 2579–2605) |
| SHA-256 | `F05922E427639A08CB5214CC4EF314689ECF2D87333CB5050003323D7631017F` |

## Como citar (ABNT)

VAN DER MAATEN, L.; HINTON, G. Visualizing Data using t-SNE. *Journal of Machine Learning Research*, v. 9, p. 2579–2605, 2008. Disponível em: <https://www.jmlr.org/papers/volume9/vandermaaten08a/vandermaaten08a.pdf>. Acesso em: 07 dez. 2026.

## O que o estudo usa deste documento

| Página | O que diz | Onde é usado |
|---|---|---|
| p. 2580 | "t-SNE is capable of capturing much of the local structure of the high-dimensional data very well, while also revealing global structure such as the presence of clusters at several scales" | Etapa 5, seção 6.3: o t-SNE privilegia a estrutura local dos dados |
| p. 2597 | "Isomap mainly focuses on modeling large geodesic distances rather than small ones" | Etapa 5, seção 6.3: o Isomap modela principalmente as grandes distâncias geodésicas |
| p. 2598 | "Like t-SNE, MVU (Weinberger et al., 2004) tries to model all of the small separations well", e, entre as fraquezas do método (seção 6.2), "the relatively local nature of t-SNE" | Etapa 5, seção 6.3: o t-SNE privilegia a estrutura local dos dados |

## Observações

- A frase da p. 2580 diz também que o t-SNE revela estrutura global, como a presença de agrupamentos (*clusters*) em várias escalas. O estudo usa o artigo só para dizer que o t-SNE **privilegia** a estrutura local, não que ele a modela com exclusividade.
- A frase da p. 2597 está na discussão sobre por que o t-SNE se sai melhor que o Isomap nos experimentos do artigo, ao lado da suscetibilidade do Isomap a "short-circuiting".
