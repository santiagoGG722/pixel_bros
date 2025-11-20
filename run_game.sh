#!/bin/bash
# Script para ejecutar Pixel Bros - Parkour City

echo "=========================================="
echo "   PIXEL BROS - PARKOUR CITY"
echo "=========================================="
echo ""

# Verificar si pygame está instalado
python -c "import pygame" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "pygame no está instalado."
    echo "Instalando pygame..."
    pip install pygame
    if [ $? -ne 0 ]; then
        echo "Error: No se pudo instalar pygame"
        exit 1
    fi
fi

echo "Iniciando juego..."
echo ""

# Ejecutar el juego
cd "$(dirname "$0")"
python main.py

exit 0
