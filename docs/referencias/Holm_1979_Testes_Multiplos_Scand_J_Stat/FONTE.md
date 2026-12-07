# Holm (1979): procedimento sequencial simples para testes múltiplos

> **Esta pasta não tem o PDF.** O artigo está no JSTOR (acesso pago). Só o resumo (*abstract*) foi lido.

## Identificação

| Campo | Informação |
|---|---|
| Título | A Simple Sequentially Rejective Multiple Test Procedure |
| Autor | Sture Holm |
| Revista | Scandinavian Journal of Statistics, v. 6, p. 65–70 |
| Ano | 1979 |
| DOI | Não tem |
| Tipo | Artigo científico revisado por pares, em inglês |

## De onde veio

| Campo | Informação |
|---|---|
| Registro consultado | OpenAlex: <https://openalex.org/W2121044470> (dados bibliográficos e resumo) |
| Data da consulta | 05/12/2026 |
| Número (fascículo) | Não confirmado. Em 07/12/2026, OpenAlex e zbMATH Open (Zbl 0402.62058) trazem v. 6, p. 65–70, sem o número do fascículo, e o artigo não está no Crossref. O "n. 2" aparece só em fonte secundária (Wikipedia, que remete a JSTOR 4615733); a página do JSTOR recusou o acesso automático. Por isso a citação abaixo não tem o número; a equipe pode conferir no JSTOR e acrescentar "n. 2" |
| O que foi lido | Dados bibliográficos e resumo. **O texto completo não foi lido.** A regra de cálculo usada no script está conferida também no resumo de Shaffer (1986), *Journal of the American Statistical Association*, v. 81, n. 395, p. 826–831, DOI 10.1080/01621459.1986.10478341, que descreve o procedimento de Holm passo a passo. |

## Como citar (ABNT)

HOLM, S. A Simple Sequentially Rejective Multiple Test Procedure. *Scandinavian Journal of Statistics*, v. 6, p. 65–70, 1979.

## O que o estudo usa deste documento

| Trecho | Onde é usado |
|---|---|
| Holm: as hipóteses "are rejected one at a time until no further rejections can be done" (o resumo no OpenAlex traz "one at a tine", erro de digitação corrigido aqui), e o teste "has a prescribed level of significance protection against error of the first kind for any combination of true hypotheses" | Etapa 6, seção 5.5: correção para as 3 comparações (neutro, fraco e forte) |
| Shaffer (1986), sobre o procedimento de Holm: o primeiro critério é α/n, e "the denominator of α′ reduced by 1 each time a hypothesis is rejected" | Etapa 6, seção 5.5 e função `holm` do script: o menor p é multiplicado por 3, o segundo por 2 e o terceiro por 1, mantendo a ordem |
