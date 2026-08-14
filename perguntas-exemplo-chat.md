# Perguntas para o chat — Assistente SESA (MVP)

Perguntas que o assistente **consegue** responder com as bases ao vivo do Portal Dados Abertos ES (sem inventar número).  
Granularidade padrão: **mensal e estadual** (exceto HEMOES, que é status por tipagem na data publicada).

---

## 1. Simples (um número ou um fato)

### Agravos
1. Quantas notificações de dengue houve em março de 2024 no ES?
2. Quantas notificações de tuberculose em 2024?
3. Qual foi o mês com mais notificações de chikungunya em 2024?
4. Quantas notificações de leptospirose em janeiro de 2026?
5. O portal publica dados de mpox / monkeypox?
6. Quantas notificações de sífilis em gestante em 2023?
7. Quantas notificações de violência interpessoal/autoprovocada em 2024?
8. Qual o total de notificações de varicela em 2025?

### Leitos
9. Quantas solicitações de leitos houve em janeiro de 2026?
10. Quantas internações reguladas em março de 2025?
11. Qual era o tempo médio em fila de leitos em janeiro de 2023?

### HEMOES
12. Como está o estoque de sangue (HEMOES) na última data publicada?
13. Quais tipagens estão em status crítico hoje (última publicação)?
14. O tipo O− está crítico ou estável na última data?

### Catálogo / transparência
15. Quais bases você consegue consultar ao vivo?
16. Quais agravos de notificação estão disponíveis no portal?
17. O que significa a série de regulação de leitos deste assistente?

### COVID (contratos)
18. Existem contratos emergenciais de COVID-19 no portal?
19. Mostre uma amostra dos contratos emergenciais da pandemia.

---

## 2. Complexas (série, tendência, semestre, comparação temporal)

### Série e tendência
20. Mostre a série mensal de dengue em 2024 no ES.
21. A série de tuberculose em 2024 teve tendência de alta ou queda?
22. Como evoluiu a dengue mês a mês em 2025?
23. Compare o total anual de dengue em 2023, 2024 e 2025.
24. Qual a variação percentual de dengue entre 2024 e 2025 (total do ano)?
25. Em 2024, dengue subiu até qual mês e depois caiu?

### Semestre / comparativo multi-ano
26. Comparativo de dengue no 1º semestre de 2024, 2025 e 2026.
27. Comparativo de dengue no 2º semestre de 2023 e 2024.
28. O 1º semestre de 2026 de dengue está maior ou menor que o de 2025?
29. Comparativo de leptospirose no 1º semestre de 2024 e 2025.
30. Comparativo de chikungunya no 1º semestre de 2024, 2025 e 2026.

### Leitos — evolução
31. As solicitações de leitos cresceram de janeiro de 2023 para janeiro de 2026?
32. Mostre a série mensal de solicitações de leitos desde 2023.
33. Compare o tempo médio em fila de leitos em jan/2023 e jan/2026.
34. Qual a tendência das solicitações de leitos ao longo de 2025?
35. Em 2024, qual mês teve mais solicitações de leitos?

### Pico / extremos
36. Qual o pior mês de dengue na série disponível do portal?
37. Em que mês de 2024 a dengue atingiu o máximo de notificações?
38. Qual o menor total mensal de solicitações de leitos em 2025?

---

## 3. Cruzamento de bases (mais de uma fonte do portal)

> O cruzamento é **no tempo / narrativa de gestão**, não linkage individual de paciente.  
> Todas as fontes abaixo são estaduais e públicas no CKAN SESA.

### Agravo × leitos (pressão epidêmica × regulação)
39. No pico de dengue de março/2024, quantas solicitações de leitos o estado registrou naquele mês?
40. Compare a evolução mensal de dengue e de solicitações de leitos em 2024.
41. Em 2024, os meses de maior dengue coincidem com maior solicitação de leitos?
42. No 1º semestre de 2024 (alta de dengue), qual foi o tempo médio em fila de leitos em março/2024?
43. Entre jan/2023 e jan/2026, solicitações de leitos subiram; a dengue no 1º semestre de 2026 está maior ou menor que em 2024?

### Agravo × outro agravo
44. Compare dengue e chikungunya mês a mês em 2024.
45. No 1º semestre de 2024, dengue e zika seguiram o mesmo padrão de alta?
46. Compare tuberculose e hanseníase (totais anuais) em 2023 e 2024.
47. Em 2024, sífilis em gestante ficou estável enquanto dengue explodia?

### HEMOES × contexto assistencial
48. Na última data do HEMOES, quais tipagens estão críticas? Isso é compatível com um cenário de alta demanda hospitalar?
49. Como está o HEMOES agora e quantas solicitações de leitos houve no último mês completo publicado?

### COVID agravo × contratos (transparência histórica)
50. Em 2021 (se houver na série de agravo COVID), houve notificações no portal e também contratos emergenciais cadastrados?
51. O portal tem microdados/contratos de COVID; o que cada tabela cobre?

### Síntese para demo / gestão
52. Monte um painel narrativo: dengue 1º semestre 2024 vs 2025 vs 2026 + solicitações de leitos em março de cada um desses anos.
53. Resuma: o que os dados abertos mostram sobre arboviroses e pressão de leitos no ES em 2024.
54. Quais tipagens HEMOES estão críticas e qual foi a dengue em agosto/2026 (mês corrente — pode estar incompleto)?

---

## 4. Perguntas boas para mostrar os gráficos

55. Mostre a série mensal de dengue em 2024 no ES. *(linha)*
56. Comparativo de dengue no 1º semestre de 2024, 2025 e 2026. *(barras por ano + série mensal)*
57. Mostre a série de solicitações de leitos desde 2023. *(linha)*
58. As solicitações de leitos cresceram de jan/2023 para jan/2026? *(barras de comparação)*
59. Como está o estoque HEMOES na última data? *(barras por tipagem)*

---

## 5. O que **não** pedir neste chat (recusa correta)

Estas perguntas existem em outras fontes (painel/Wiki), mas **não** entram no MVP ao vivo:

- Dengue em Cariacica / por bairro / nesta semana  
- Mortalidade ou nascidos vivos ao vivo (SIM/SINASC no portal estão vazios)  
- Fila de UTI de um hospital específico  
- Quantos processos de judicialização em 2025  
- “Devo tomar remédio X?” / orientação clínica  

Resposta esperada: explicar o limite e apontar painel IJSN/Mosquito, Wiki de microdados, etc.

---

## Sugestão de roteiro de demonstração (5 minutos)

1. **Simples:** pergunta 1 (dengue mar/2024 → 67.590)  
2. **Série + gráfico:** pergunta 20  
3. **Complexo multi-ano:** pergunta 26 (1º semestre 2024–2026)  
4. **Cruzamento:** pergunta 39 ou 40 (dengue × leitos)  
5. **Operacional:** pergunta 12 (HEMOES)  
6. **Recusa honesta:** “dengue em Cariacica esta semana”

---

*Alinhado ao escopo validado em `proposta-assistente-dados-abertos-sesa.md` e às tools do MVP (`consultar_agravo`, `consultar_leitos`, `consultar_estoque_sangue`, `consultar_contratos_covid`, `comparar_semestres_agravo` + tools matemáticas).*
