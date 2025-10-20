# Proyecto Grafo

Este proyecto procesa texto o documentos PDF para extraer entidades y relaciones, generando un grafo de conocimiento interactivo.

## Características

- Extracción de entidades mediante patrones de expresión regular
- Extracción de relaciones basada en co-ocurrencia en oraciones
- Visualización interactiva del grafo utilizando PyVis
- Soporte para procesamiento de documentos PDF
- Interfaz de línea de comandos fácil de usar

## Requisitos

- Python 3.6 o superior
- Dependencias listadas en `requirements.txt`

## Instalación

1. Clona este repositorio:
   ```bash
   git clone https://github.com/tuusuario/proyecto_grafo.git
   cd proyecto_grafo
   ```

2. Crea y activa un entorno virtual (recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

   O instala el paquete en modo desarrollo:
   ```bash
   pip install -e .
   ```

## Uso

### Desde la línea de comandos:

```bash
# Usar el texto de ejemplo
grafo

# Procesar un archivo de texto
grafo documento.txt

# Procesar un archivo PDF
grafo documento.pdf

# Especificar archivo de salida
grafo documento.txt -o grafo_resultado.html

# Ver todas las opciones
grafo --help
```

### Como módulo de Python:

```python
from proyecto_grafo import process_text_to_graph

# Texto de ejemplo
text = """
El cáncer de mama canino es una enfermedad común. 
La formación de túbulos disminuidos está asociada con un mayor grado de malignidad.
"""

# Procesar el texto y generar el grafo
graph, entities, relations = process_text_to_graph(text, output_path="mi_grafo.html")

print(f"Entidades encontradas: {len(entities)}")
print(f"Relaciones encontradas: {len(relations)}")
```

## Estructura del Proyecto

```
proyecto_grafo/
├── __init__.py           # Inicialización del paquete
├── __main__.py           # Punto de entrada principal
├── config.py             # Configuración y constantes
├── entities.py           # Extracción de entidades
├── relations.py          # Extracción de relaciones
├── graph_utils.py        # Construcción y visualización del grafo
├── pdf_utils.py          # Utilidades para manejo de PDFs
└── tests/                # Pruebas unitarias
```

## Requisitos del Sistema

- Python 3.6+
- Dependencias principales:
  - networkx
  - pyvis
  - pymupdf (para soporte de PDF)
  - spacy (para mejor procesamiento de texto)
  - transformers (opcional, para modelos avanzados de NLP)

## Licencia

MIT

## Contribuciones

Las contribuciones son bienvenidas. Por favor, envía un Pull Request o abre un issue para discutir los cambios propuestos.

---

Desarrollado con ❤️ para el análisis de texto y generación de conocimiento.
