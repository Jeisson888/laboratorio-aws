# 🍲 Plataforma de Recetas Tradicionales - FastAPI

Este proyecto es una API desarrollada con **FastAPI** para gestionar recetas gastronómicas tradicionales de regiones rurales como Boyacá. Incluye subida de imágenes, almacenamiento en MongoDB y estructura modular.

---

## 🚀 Requisitos previos

Asegúrate de tener instalado:

- Python 3.10 o superior
- Git (opcional, para clonar el proyecto)
- MongoDB (en ejecución local o conexión a MongoDB Atlas)

---

## 🧪 Crear y activar entorno virtual

### 1. Clona el repositorio
```bash
git clone https://github.com/tu_usuario/tu_proyecto.git
cd tu_proyecto

## Crear el entorno virtual
python -m venv venv

## Activar el entorno virtual
venv\Scripts\activate

## Instalar las dependencias desde requirements.txt
pip install -r requirements.txt


# Ejecutra el servidor FastAPI
uvicorn app:app --reload

