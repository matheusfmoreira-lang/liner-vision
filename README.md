# Liner Vision - Inspecao Visual de Impressao Flexografica

O **Liner Vision** apoia a inspeção visual de impressão flexográfica em embalagens flexíveis da Liner Plásticos. O sistema compara uma **amostra padrão aprovada** com uma **amostra coletada na produção**, destaca regiões suspeitas e traduz o resultado para uma decisão operacional simples.

## Fluxo de uso pelo operador

1. Entrar no sistema com credencial autorizada.
2. Selecionar ou capturar a amostra padrão aprovada em PNG, JPG ou PDF.
3. Selecionar ou capturar a amostra coletada na máquina em PNG, JPG ou PDF.
4. Escolher o perfil de sensibilidade na barra lateral.
5. Informar linha, turno, OP ou identificação da amostra.
6. Clicar em **Executar inspeção**.
7. Avaliar o status: `APROVADO`, `REAVALIAR` ou `POSSÍVEL FALHA`.
8. Usar a orientação operacional para liberar, repetir foto ou chamar qualidade.

## Upload de PDF

O app aceita arquivos `PNG`, `JPG`, `JPEG` e `PDF` para a amostra padrão e para a amostra coletada. Quando um PDF é enviado, o operador escolhe a página desejada, o sistema renderiza essa página como imagem RGB e somente depois envia a imagem para o pipeline de inspeção.

Use PDF sem senha e com a arte em boa resolução. Se o arquivo tiver várias páginas, selecione apenas a página correspondente à amostra que será analisada.

## Pipeline V3

O pipeline V3 foi criado para detectar diferenças pequenas que o fluxo antigo podia apagar. As principais etapas são:

1. validação das imagens;
2. redimensionamento controlado;
3. correção leve de iluminação com Gray World e CLAHE;
4. alinhamento automático por AKAZE/ORB e fallback por ECC;
5. comparação multicanal em cinza, LAB, HSV, bordas e estrutura local;
6. detector dedicado para traços finos, escrita, riscos e simulações de código de barras;
7. fusão ponderada de máscaras;
8. limpeza morfológica sem remover sinais finos;
9. classificação das regiões por tipo provável e criticidade;
10. geração de máscara, mapa de calor, imagem alinhada e resultado marcado;
11. métricas de captura, iluminação, alinhamento e confiabilidade.

## Perfis de sensibilidade

- **Rotina**: uso diário, menor sensibilidade a ruídos.
- **Rigorosa**: padrão recomendado para qualidade e líderes de impressão.
- **Muito sensível**: detecta alterações pequenas com maior chance de falso positivo.
- **Engenharia/Teste**: investigação técnica, validação de defeitos pequenos e calibração.

## Qualidade da captura

O resultado depende muito da foto. Para reduzir falso alarme e perda de detecção:

- use suporte fixo para câmera;
- mantenha distância fixa;
- use iluminação branca difusa;
- evite reflexo no filme;
- mantenha fundo fosco;
- use gabarito físico para posicionar a amostra;
- trave foco e exposição quando possível;
- evite zoom digital;
- limpe a lente antes da captura.

Quando a qualidade aparecer como `REFAZER FOTO`, o sistema ainda permite processar, mas a confiabilidade cai.

## Resultado operacional

- **APROVADO**: poucas diferenças, baixa criticidade e foto confiável.
- **REAVALIAR**: diferenças pequenas, alinhamento parcial, iluminação ruim ou incerteza.
- **POSSÍVEL FALHA**: traço fino relevante, objeto adicionado/removido, deslocamento perceptível, alteração estrutural grande ou múltiplas regiões críticas.

## Histórico e exportação

O app mantém histórico apenas na sessão do Streamlit, com data/hora, usuário, linha, turno, perfil, status, percentual de diferença, regiões, qualidade da captura, alinhamento e observações. O operador pode baixar um CSV da sessão.

Imagens industriais reais, histórico local, resultados e credenciais não devem ser versionados no Git.

## Execução local

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Se não houver ambiente virtual:

```powershell
python -m streamlit run app.py
```

## Avaliação sintética

O script abaixo gera casos sintéticos e salva uma tabela em `resultados/avaliacao_pipeline_v3.csv`.

```powershell
python scripts\avaliar_pipeline_v3.py
```

## Testes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

ou:

```powershell
python -m pytest -q
```

## Limitações

- O sistema apoia a decisão, mas não substitui a análise da qualidade.
- Variação forte de perspectiva, foco ruim, reflexo ou baixa resolução podem reduzir a confiabilidade.
- Filmes muito brilhantes exigem melhor controle de iluminação.
- Produtos diferentes podem precisar de calibração de sensibilidade.
- A classificação do tipo provável é heurística e deve ser validada com casos reais da fábrica.

## Próximos passos

- Capturar dataset real rotulado com autorização da empresa.
- Definir gabarito físico com marcadores/fiduciais.
- Calibrar perfis por arte, substrato e criticidade do cliente.
- Avaliar YOLO ou outro detector treinado quando houver dataset rotulado suficiente.
