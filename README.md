# Laboratorio No. 3 - Teoría de la Computación

## Integrantes

- Anggelie Lizeth Velásquez Asencio - 221181
- Biancka Mery Alessandra Raxón Ajcuc - 24960
- Diana Alejandra Sosa Pereira - 241040

## Contenido

Este repositorio contiene:

- `main.py`: conversión de expresiones regulares infix a postfix mediante Shunting Yard.
- Construcción del árbol abstracto sintáctico (AST) usando una pila.
- Simplificación de los operadores `+` y `?`.
- Generación gráfica de los árboles mediante Graphviz.
- `ejercicio_2/ejercicio_2.tex`: procedimiento del Lema de Arden.
- `ejercicio_2/ejercicio_2.pdf`: versión compilada del procedimiento.

## Requisitos

- Python 3.10 o superior.
- Graphviz instalado en Windows.
- La librería de Python `graphviz`.

## Instalación

### 1. Instalar las dependencias de Python

En la terminal de Visual Studio Code:

```bash
pip install -r requirements.txt
```

### 2. Instalar Graphviz en Windows

Instalar Graphviz y verificar que la carpeta `bin` se encuentre en la variable de entorno `PATH`.

Después, cerrar y volver a abrir Visual Studio Code.

Para comprobar la instalación:

```bash
dot -V
```

## Ejecución

Desde la carpeta raíz del proyecto:

```bash
python main.py
```

El programa lee las expresiones de `expresiones.txt` y crea:

```text
arboles/ast_1.png
arboles/ast_2.png
arboles/ast_3.png
arboles/ast_4.png
```

## Expresiones procesadas

```text
(a*|b*)+
((ε|a)|b*)*
(a|b)*abb(a|b)*
0?(1?)?0*
```

## Simplificaciones utilizadas

```text
a+ = aa*
a? = a|ε
```

## Video

[**Ver video**](https://youtu.be/VEmBa_W4A3U)
