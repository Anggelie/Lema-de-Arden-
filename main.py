from __future__ import annotations

import copy
import os
from dataclasses import dataclass
from typing import Optional

from graphviz import Digraph


@dataclass
class Node:
    value: str
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def is_operand(token: str) -> bool:
    """Determina si un símbolo es un operando."""
    return token.isalnum() or token == "ε"


def tokenize(expression: str) -> list[str]:
    """Elimina espacios y separa la expresión en símbolos."""
    return list(expression.replace(" ", ""))


def needs_concatenation(previous: str, current: str) -> bool:
    """Indica si se debe insertar concatenación explícita."""
    previous_can_end = (
        is_operand(previous)
        or previous == ")"
        or previous in {"*", "+", "?"}
    )
    current_can_start = is_operand(current) or current == "("
    return previous_can_end and current_can_start


def insert_concatenation(tokens: list[str]) -> list[str]:
    """Inserta el operador punto para representar concatenación."""
    if not tokens:
        return []

    result = [tokens[0]]

    for index in range(1, len(tokens)):
        previous = tokens[index - 1]
        current = tokens[index]

        if needs_concatenation(previous, current):
            result.append(".")

        result.append(current)

    return result


def infix_to_postfix(expression: str) -> list[str]:
    """Convierte una expresión regular infix a postfix con Shunting Yard."""
    tokens = insert_concatenation(tokenize(expression))

    output: list[str] = []
    operators: list[str] = []

    precedence = {
        "|": 1,
        ".": 2,
    }

    unary_operators = {"*", "+", "?"}

    for token in tokens:
        if is_operand(token):
            output.append(token)

        elif token == "(":
            operators.append(token)

        elif token == ")":
            while operators and operators[-1] != "(":
                output.append(operators.pop())

            if not operators:
                raise ValueError("Paréntesis incorrectos.")

            operators.pop()

        elif token in unary_operators:
            # *, + y ? son operadores postfix.
            output.append(token)

        elif token in precedence:
            while (
                operators
                and operators[-1] != "("
                and operators[-1] in precedence
                and precedence[operators[-1]] >= precedence[token]
            ):
                output.append(operators.pop())

            operators.append(token)

        else:
            raise ValueError(f"Símbolo no reconocido: {token}")

    while operators:
        operator = operators.pop()

        if operator in {"(", ")"}:
            raise ValueError("Paréntesis incorrectos.")

        output.append(operator)

    return output


def postfix_to_ast(postfix: list[str]) -> Node:
    """Convierte postfix a un árbol abstracto sintáctico mediante una pila."""
    stack: list[Node] = []

    for token in postfix:
        if is_operand(token):
            stack.append(Node(token))

        elif token == "*":
            if not stack:
                raise ValueError("Falta un operando para *.")

            child = stack.pop()
            stack.append(Node("*", left=child))

        elif token == "?":
            if not stack:
                raise ValueError("Falta un operando para ?.")

            child = stack.pop()

            # a? = a | ε
            stack.append(
                Node("|", left=child, right=Node("ε"))
            )

        elif token == "+":
            if not stack:
                raise ValueError("Falta un operando para +.")

            child = stack.pop()

            # a+ = a.a*
            child_copy = copy.deepcopy(child)
            stack.append(
                Node(
                    ".",
                    left=child,
                    right=Node("*", left=child_copy),
                )
            )

        elif token in {".", "|"}:
            if len(stack) < 2:
                raise ValueError(
                    f"Faltan operandos para el operador {token}."
                )

            right = stack.pop()
            left = stack.pop()
            stack.append(Node(token, left=left, right=right))

        else:
            raise ValueError(f"Operador no reconocido: {token}")

    if len(stack) != 1:
        raise ValueError("No fue posible construir correctamente el AST.")

    return stack.pop()


def ast_to_postfix(node: Optional[Node]) -> list[str]:
    """Obtiene el recorrido postfix del AST ya simplificado."""
    if node is None:
        return []

    result: list[str] = []
    result.extend(ast_to_postfix(node.left))
    result.extend(ast_to_postfix(node.right))
    result.append(node.value)
    return result


def draw_ast(
    root: Node,
    file_name: str,
    output_directory: str = "arboles",
) -> None:
    """Genera una imagen PNG del árbol con Graphviz."""
    os.makedirs(output_directory, exist_ok=True)

    graph = Digraph(name="AST", format="png")
    graph.attr(
        rankdir="TB",
        label="Árbol abstracto sintáctico",
        labelloc="t",
    )

    counter = [0]

    def add_node(node: Node) -> str:
        node_id = f"n{counter[0]}"
        counter[0] += 1

        label = "·" if node.value == "." else node.value
        graph.node(node_id, label=label, shape="circle")

        if node.left is not None:
            left_id = add_node(node.left)
            graph.edge(node_id, left_id)

        if node.right is not None:
            right_id = add_node(node.right)
            graph.edge(node_id, right_id)

        return node_id

    add_node(root)

    path = os.path.join(output_directory, file_name)
    graph.render(filename=path, cleanup=True, view=False)


def process_expression(expression: str, expression_number: int) -> None:
    """Procesa una expresión, muestra sus resultados y dibuja su AST."""
    postfix_with_extensions = infix_to_postfix(expression)
    root = postfix_to_ast(postfix_with_extensions)
    simplified_postfix = ast_to_postfix(root)

    print("-" * 64)
    print(f"Expresión {expression_number}")
    print(f"Infix: {expression}")
    print("Postfix original: " + "".join(postfix_with_extensions))
    print("Postfix simplificado: " + "".join(simplified_postfix))

    file_name = f"ast_{expression_number}"
    draw_ast(root=root, file_name=file_name)

    print(f"Árbol generado: arboles/{file_name}.png")


def read_expressions(file_path: str) -> list[str]:
    """Lee una expresión regular por línea."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"No se encontró el archivo: {file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


def main() -> None:
    try:
        expressions = read_expressions("expresiones.txt")

        for index, expression in enumerate(expressions, start=1):
            process_expression(expression, index)

        print("-" * 64)
        print("Todas las expresiones fueron procesadas correctamente.")

    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}")

    except Exception as error:
        print(f"Ocurrió un error inesperado: {error}")


if __name__ == "__main__":
    main()
