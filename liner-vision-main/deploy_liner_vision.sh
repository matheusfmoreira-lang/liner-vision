#!/bin/bash

echo "=========================================="
echo "  LINER VISION - DEPLOY AUTOMATICO"
echo "=========================================="
echo ""
echo "Este script ira:"
echo "1. Verificar a estrutura do projeto"
echo "2. Criar o requirements.txt"
echo "3. Criar o .gitignore"
echo "4. Inicializar o Git"
echo "5. Fazer commit local"
echo "6. Orientar o envio para o GitHub"
echo ""
echo "=========================================="
echo ""

# 1. Verificar se esta na pasta correta
echo "Verificando diretorio atual..."
pwd
echo ""

# 2. Verificar se app.py existe
if [ -f "app.py" ]; then
    echo "app.py encontrado"
else
    echo "app.py NAO encontrado! Voce esta na pasta correta?"
    echo "Use: cd /caminho/para/liner-vision"
    exit 1
fi

# 3. Criar requirements.txt automaticamente
echo ""
echo "Criando requirements.txt..."
cat > requirements.txt << EOF
streamlit>=1.28.0
opencv-python>=4.8.0
numpy>=1.24.0
Pillow>=10.0.0
matplotlib>=3.7.0
EOF
echo "requirements.txt criado!"

# 4. Criar .gitignore
echo ""
echo "Criando .gitignore..."
cat > .gitignore << EOF
__pycache__/
*.pyc
.venv/
venv/
.env
.DS_Store
*.log
resultados/
temp/
EOF
echo ".gitignore criado!"

# 5. Inicializar Git e criar commit local
echo ""
echo "Configurando Git..."
git init
git add .
git commit -m "Primeira versao Liner Vision - Inspecao Visual"
git branch -M main
echo "Git configurado!"

# 6. Instrucoes para o GitHub
echo ""
echo "=========================================="
echo "  PROXIMOS PASSOS NO GITHUB"
echo "=========================================="
echo ""
echo "1. Acesse: https://github.com/new"
echo "2. Repository name: liner-vision"
echo "3. Deixe como PUBLICO (Public)"
echo "4. NAO marque 'Add a README file'"
echo "5. Clique em 'Create repository'"
echo ""
read -p "Pressione ENTER depois de criar o repositorio no GitHub..."
echo ""
echo "Conectando ao repositorio remoto..."
git remote remove origin 2>/dev/null
git remote add origin https://github.com/matheusfmoreira-lang/liner-vision.git
git push -u origin main
echo ""
echo "=========================================="
echo "  DEPLOY CONCLUIDO"
echo "=========================================="
echo ""
echo "Agora acesse: https://share.streamlit.io"
echo "Repository: matheusfmoreira-lang/liner-vision"
echo "Branch: main"
echo "Main file: app.py"
echo ""
echo "=========================================="
echo ""

# 7. Mostrar arquivos preparados
echo "Arquivos preparados para o deploy:"
ls -la app.py requirements.txt .gitignore 2>/dev/null
echo ""
echo "Pronto! Agora siga as instrucoes acima para criar o repositorio no GitHub."
