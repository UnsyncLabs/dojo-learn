<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Python fuera de Dojo

## Por qué importa

En Dojo escribes un programa y lo ejecutas en la mesa. En tu equipo puedes guardar la lógica en varios archivos, instalar herramientas para ese proyecto y repetir las mismas pruebas cada vez que cambies algo. Aquí prepararás una carpeta pequeña con el cálculo de un promedio.

## Crea y activa el entorno

Con Python 3 instalado, crea una carpeta `reading-report` y abre una terminal en ella. `venv` crea un entorno virtual en `.venv` con un intérprete y un lugar para instalar los paquetes del proyecto. Usa estos comandos según tu sistema.

**Windows, PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS y Linux, Bash o Zsh**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

La activación hace que `python` apunte al intérprete del entorno en esa terminal. Puedes comprobar la ruta con `python -c "import sys; print(sys.executable)"`. Antes de correrlo, predice qué carpeta aparecerá en la ruta. Cuando abras una terminal nueva, activa el entorno otra vez. Si PowerShell bloquea el script de activación, puedes ejecutar `.\.venv\Scripts\python.exe` en lugar de `python` en los comandos siguientes.

## Instala la herramienta de pruebas

Crea `requirements.txt` en la carpeta del proyecto con esta línea.

```text
pytest
```

Instala lo que figure en el archivo con el `pip` del intérprete activo. La instalación necesita acceso al índice de paquetes o una copia local de los paquetes. Guarda `requirements.txt` junto al código para poder reinstalar las dependencias en otro entorno.

```shell
python -m pip install -r requirements.txt
python -m pip show pytest
```

Predice antes de correr. Si activaste `.venv`, ¿qué carpeta debería aparecer en la ruta que imprime `pip show`? La línea `Location` indica dónde se instaló el paquete.

## Divide el cálculo y el arranque

Guarda la función en `readings.py`. Devuelve cero cuando la lista está vacía. El bloque muestra también dos llamadas de prueba. Copia al archivo solo la definición de la función.

```python run
def average(values):
    if not values:
        return 0
    return sum(values) / len(values)


print(average([2, 4, 6]))
print(average([]))
```

Predice antes de correr. ¿Qué sale para las tres lecturas? ¿Qué valor sale para la lista vacía?

En la misma carpeta crea `main.py`. El `import` busca la función en tu módulo `readings.py`. Con la condición de arranque puedes importar `main` sin imprimir el informe.

```python
from readings import average


def main():
    print(average([2, 4, 6]))


if __name__ == "__main__":
    main()
```

Ejecuta desde la carpeta. Predice cuál de estas dos líneas imprime el promedio y cuál queda en silencio.

```shell
python main.py
python -c "import main"
```

## Ejecuta tu primera prueba

Antes de crear el archivo, prueba una aserción por sí sola. Predice antes de correr si verás texto en la mesa cuando la igualdad se cumpla.

```python run
result = sum([2, 4, 6]) / 3
assert result == 4
```

Crea `test_readings.py` junto a los otros archivos. `pytest` encuentra archivos cuyo nombre empieza por `test_` y ejecuta las funciones cuyo nombre empieza igual. La función de prueba usa `assert` para comparar lo que devuelve tu función con el valor esperado.

```python
from readings import average


def test_average():
    assert average([2, 4, 6]) == 4
```

Ejecuta la prueba con el mismo intérprete que usaste para instalar la herramienta.

```shell
python -m pytest -q
```

Predice antes de correr. Si cambias el valor esperado de `4` a `5`, ¿qué mostrará el informe? Prueba ese cambio y después restaura el `4` para volver a ver una prueba aprobada.

## Errores típicos

- `No module named pytest`. Comprueba el intérprete activo e instala las dependencias con ese mismo `python`.
- En PowerShell, `Activate.ps1` puede fallar con «la ejecución de scripts está deshabilitada en este sistema». Permite tus propios scripts una vez con `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a activar el entorno.
- `ModuleNotFoundError: No module named 'readings'`. Guarda el módulo como `readings.py` al lado de `main.py` y de la prueba.
- Si la terminal dice que no encuentra `main.py`, comprueba que estás en la carpeta del proyecto con `Get-Location` en PowerShell o `pwd` en Bash o Zsh.

## Para practicar

- Agrega una prueba para confirmar qué devuelve la función cuando no hay lecturas.
- Separa el parseo y el arranque de uno de los retos del proyecto en dos archivos. Usa una entrada mala para comprobar cómo se propaga la excepción.
