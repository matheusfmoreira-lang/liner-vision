# Liner Vision — Inspeção Visual de Impressão Flexográfica

O **Liner Vision** é um sistema em Python para apoiar a inspeção visual de impressão flexográfica no contexto da **Liner Plásticos**, uma indústria de embalagens plásticas flexíveis.

O objetivo do projeto é comparar uma **amostra padrão aprovada** com uma **amostra coletada na máquina impressora flexográfica**, detectar inconsistências visuais, circular automaticamente regiões suspeitas e gerar evidências para apoiar a decisão operacional.

## Estrutura do projeto

```text
liner_vision/
├── imagens/
│   ├── amostra_padrao.jpg
│   └── amostra_maquina.jpg
├── resultados/
├── src/
│   ├── __init__.py
│   ├── processamento.py
│   ├── inspecao.py
│   └── relatorio.py
├── app.py
├── main.py
├── requirements.txt
└── README.md
```

## Funcionamento

1. O operador seleciona a amostra padrão aprovada.
2. O operador seleciona a amostra retirada da máquina.
3. O sistema carrega as imagens com OpenCV.
4. A amostra da máquina é redimensionada para o mesmo tamanho da amostra padrão.
5. As duas amostras são convertidas para escala de cinza.
6. O sistema aplica GaussianBlur para reduzir ruídos.
7. A diferença absoluta entre as amostras é calculada.
8. Um threshold destaca inconsistências relevantes.
9. Uma operação morfológica remove pequenos ruídos.
10. O sistema detecta contornos, circula regiões suspeitas e numera cada inconsistência.
11. O percentual de inconsistência visual é calculado.
12. A inspeção é classificada como `APROVADO`, `ATENÇÃO` ou `POSSÍVEL FALHA DE IMPRESSÃO`.
13. As evidências e o relatório CSV são salvos na pasta `resultados/`.

## Arquivos de entrada

```text
imagens/amostra_padrao.jpg
imagens/amostra_maquina.jpg
```

## Arquivos de saída

```text
resultados/01_mapa_diferencas.jpg
resultados/02_mascara_inconsistencias.jpg
resultados/03_inspecao_visual_liner.jpg
resultados/relatorio_inspecao_liner.csv
```

## Classificação

- `APROVADO`: inconsistência visual até 1%.
- `ATENÇÃO`: inconsistência visual acima de 1% e até 2%.
- `POSSÍVEL FALHA DE IMPRESSÃO`: inconsistência visual acima de 2%.

## Execução pelo terminal

```powershell
.\.venv\Scripts\python.exe main.py
```

## Execução da interface

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

## Limitações

- O sistema compara imagens já capturadas; ele não controla iluminação, foco, câmera ou posicionamento da amostra.
- Variações de escala, rotação, perspectiva e brilho podem influenciar o percentual de inconsistência.
- O resultado deve apoiar a decisão do operador, não substituir uma análise técnica de qualidade.
- Os limiares podem precisar de calibração conforme arte, substrato, tinta, clichê, velocidade e condição da impressora.

## Próximos passos

- Adicionar alinhamento automático entre amostras antes da comparação.
- Registrar usuário, máquina, ordem de produção e produto no relatório CSV.
- Criar histórico visual por lote.
- Incluir calibração por tipo de embalagem e criticidade do cliente.
- Avaliar técnicas adicionais, como SSIM, correção de perspectiva e segmentação por cor.
