# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Resolve localized catalog fields and API error messages."""

LANGUAGES = {"es": "Spanish (español)", "en": "English (inglés)"}
TEXT_FIELDS = {"titulo", "descripcion", "resumen", "temas", "tema", "enunciado",
               "pistas", "practica", "parte", "codigo_inicial"}
ERRORS = {
    "python_wasm_download": {"es": "Falló la descarga o verificación de Python. Comprueba tu conexión y vuelve a intentarlo.",
                             "en": "Python could not be downloaded or verified. Check your connection and try again."},
    "language_remove": {"es": "No se pudo eliminar la caché del lenguaje.",
                        "en": "The language cache could not be removed."},
    "rust_wasm_download": {"es": "No se pudo descargar o verificar el compilador Rust.",
                           "en": "Could not download or verify the Rust compiler."},
    "rust_wasm_downloadable": {"es": "Se descarga al usarlo (≈100 MB)",
                                "en": "Downloads on first use (≈100 MB)"},
    "rust_wasm_ready": {"es": "Listo", "en": "Ready"},
    "rust_macos_pending": {"es": "No disponible en macOS todavía", "en": "Not available on macOS yet"},
    "rust_platform_unavailable": {"es": "Rust no está disponible en esta plataforma.",
                                   "en": "Rust is unavailable on this platform."},
    "rust_wasm_unavailable": {"es": "No se pudo iniciar el compilador Rust aislado en Windows.",
                              "en": "Could not start the isolated Rust compiler on Windows."},
    "java_wasm_download": {"es": "No se pudo descargar o verificar el compilador Java.",
                          "en": "Could not download or verify the Java compiler."},
    "cpp_wasm_download": {"es": "No se pudo descargar o verificar el compilador C++.",
                          "en": "Could not download or verify the C++ compiler."},
    "rust_no_sandbox": {"es": "Rust no disponible en este sistema. Para ejecutar Rust, Dojo necesita un entorno aislado con Bubblewrap en Linux.", "en": "Rust is unavailable on this system. To run Rust, Dojo needs an isolated environment with Bubblewrap on Linux."},
    "pdf_reader_download": {"es": "Falló la descarga o verificación del lector de PDF.", "en": "The PDF reader could not be downloaded or verified."},
    "pdf_extract_required": {"es": "Abre el PDF en Dojo para extraer sus secciones.", "en": "Open the PDF in Dojo to extract its sections."},
    "pdf_no_text": {
        "es": "Este PDF no tiene texto seleccionable (parece escaneado). Dojo necesita un PDF con capa de texto.",
        "en": "This PDF has no selectable text (it appears to be scanned). Dojo needs a PDF with a text layer.",
    },
    "pdf_extraction_invalid": {"es": "Los datos extraídos del PDF no son válidos.", "en": "The extracted PDF data is invalid."},
    "pdf_reader_ready": {"es": "Lector de PDF disponible.", "en": "PDF reader is available."},
    "pdf_reader_available": {"es": "El lector de PDF se puede descargar desde Ajustes.", "en": "The PDF reader can be downloaded in Settings."},
    "generation_no_sandbox": {"es": "No se pueden generar retos en este sistema. Dojo necesita Bubblewrap en Linux para comprobarlos de forma aislada.", "en": "Challenge generation is unavailable on this system. Dojo needs Bubblewrap on Linux to validate challenges in isolation."},
    "runner_path": {"es": "Ruta no permitida en el runner.", "en": "Path denied on the runner origin."},
    "host": {"es": "Host no permitido.", "en": "Host denied."},
    "origin": {"es": "Origen no permitido.", "en": "Origin denied."},
    "terminal_peer": {"es": "La terminal solo admite conexiones locales directas.", "en": "Terminal access requires a direct loopback connection."},
    "terminal_token": {"es": "Token de terminal inválido.", "en": "Invalid terminal token."},
    "terminal_changed": {"es": "Los casos cambiaron. Vuelve a bajar el reto.", "en": "The test cases changed. Download the challenge again."},
    "terminal_unavailable": {"es": "No se pudo guardar el emparejamiento de la terminal.", "en": "Could not save terminal pairing."},
    "terminal_busy": {"es": "Dojo está comprobando otro reto desde la terminal.", "en": "Dojo is busy checking another challenge from the terminal."},
    "terminal_open_app": {"es": "Abre Dojo para comprobar el reto en este sistema.", "en": "Open Dojo to check the challenge on this system."},
    "terminal_command_conflict": {"es": "Ya existe un comando dojo en esa ubicación. Puedes quitarlo desde aquí si es de Dojo.", "en": "A dojo command already exists at that location. You can remove it here if Dojo installed it."},
    "terminal_command_write": {"es": "No se pudo configurar el comando dojo.", "en": "Could not configure the dojo command."},
    "content_length": {"es": "Content-Length inválido.", "en": "Invalid Content-Length."},
    "too_large": {"es": "Petición demasiado grande.", "en": "Request too large."},
    "draft_limit": {"es": "Se alcanzó el límite de borradores.",
                    "en": "The draft limit has been reached."},
    "language": {"es": "Elige es o en.", "en": "Choose es or en."},
    "challenge_missing": {"es": "No existe ese reto.", "en": "Challenge not found."},
    "route_missing": {"es": "No existe esa ruta.", "en": "Route not found."},
    "unit_missing": {"es": "No existe esa unidad.", "en": "Unit not found."},
    "section_missing": {"es": "No existe esa sección.", "en": "Section not found."},
    "book_missing": {"es": "Esta ruta no tiene libro.", "en": "This route has no book."},
    "lesson_missing": {"es": "Esta unidad no tiene lección.", "en": "This unit has no lesson."},
    "book_read": {"es": "No se pudo leer el libro.", "en": "Could not read the book."},
    "book_format": {"es": "Elige PDF, EPUB, Markdown, HTML o ZIP.", "en": "Choose PDF, EPUB, Markdown, HTML, or ZIP."},
    "book_drm": {"es": "Este libro tiene DRM y Dojo no puede abrirlo.", "en": "This book has DRM and Dojo cannot open it."},
    "book_invalid": {"es": "No se pudo leer el libro o el archivo no es válido.", "en": "The book could not be read or the file is invalid."},
    "book_limits": {"es": "El libro supera los límites de tamaño o complejidad.", "en": "The book exceeds the size or complexity limits."},
    "book_timeout": {"es": "El libro tardó demasiado en procesarse.", "en": "The book took too long to process."},
    "book_exercises_busy": {"es": "Ya se están preparando retos para este capítulo.", "en": "Challenges for this chapter are already being prepared."},
    "book_exercises_limit": {"es": "Hay demasiado texto de ejercicios para procesar de una vez.", "en": "There is too much exercise text to process at once."},
    "pdf_size": {"es": "El PDF es demasiado grande.", "en": "The PDF is too large."},
    "pdf_invalid": {"es": "El archivo debe ser un PDF.", "en": "The file must be a PDF."},
    "route_create": {"es": "No se pudo crear la ruta.", "en": "Could not create the route."},
    "attempt_failed": {"es": "El intento {number} no pasó la validación.", "en": "Attempt {number} failed validation."},
    "challenge_invalid": {"es": "La IA no creó un reto válido.", "en": "The AI did not create a valid challenge."},
    "challenge_validation": {"es": "No se pudo validar el reto.", "en": "Could not validate the challenge."},
    "sin_proveedor": {"es": "Configura la IA o instala la CLI seleccionada.", "en": "Set up AI or install the selected CLI."},
    "ai_cli_macos_pending": {"es": "Próximamente en macOS. Por ahora, elige otro proveedor de IA.", "en": "Coming soon on macOS. Choose another AI provider for now."},
    "ai_cli_needs_appcontainer": {"es": "Windows no pudo verificar el aislamiento de AppContainer. Elige otro proveedor de IA.", "en": "Windows could not verify AppContainer isolation. Choose another AI provider."},
    "ai_cli_needs_bwrap": {"es": "Necesita Bubblewrap con aislamiento activo. Puedes elegir otro proveedor de IA.", "en": "Requires working Bubblewrap isolation. You can choose another AI provider."},
    "ai_antigravity_sign_in": {"es": "Inicia sesión en Antigravity con `agy` y vuelve a probar.", "en": "Sign in to Antigravity with `agy` and test again."},
    "ai_codex_sign_in": {"es": "Inicia sesión con ChatGPT desde el asistente de IA.", "en": "Sign in to ChatGPT from the AI setup dialog."},
    "sin_clave": {"es": "Configura una clave válida para este proveedor.", "en": "Set a valid API key for this provider."},
    "tiempo": {"es": "La petición a la IA agotó el tiempo.", "en": "The AI request timed out."},
    "limite": {"es": "La IA está ocupada o alcanzó el límite de uso. Inténtalo de nuevo.", "en": "AI is busy or reached its usage limit. Try again."},
    "respuesta_invalida": {"es": "La IA devolvió una respuesta inválida.", "en": "AI returned an invalid response."},
    "proveedor": {"es": "El proveedor de IA no está disponible. Revisa su configuración.", "en": "The AI provider is unavailable. Check its settings."},
    "configura_modelos": {"es": "Elige un modelo en los ajustes de IA.", "en": "Choose a model in AI settings."},
    "ai_ready": {"es": "IA configurada", "en": "AI configured"},
    "rust_input": {"es": "Se esperaba código Rust y casos dentro de los límites.", "en": "Expected Rust code and test cases within the limits."},
    "rust_busy": {"es": "Rust está ocupado. Inténtalo de nuevo.", "en": "Rust is busy. Try again."},
    "rust_unavailable": {"es": "El runner de Rust no está disponible. Revisa el diagnóstico.", "en": "The Rust runner is unavailable. Check the diagnostic report."},
    "rust_timeout": {"es": "Tiempo agotado.", "en": "Time limit exceeded."},
    "rust_output": {"es": "Salida cortada: supera 64 KiB.", "en": "Output truncated: exceeds 64 KiB."},
    "rust_exit": {"es": "El proceso terminó con código {exit_code}.", "en": "The process exited with code {exit_code}."},
    "rust_compile": {"es": "Rust no generó el ejecutable.", "en": "Rust did not produce an executable."},
    "compiled_no_sandbox": {"es": "C++ y Java requieren Linux con Bubblewrap operativo.", "en": "C++ and Java require Linux with working Bubblewrap."},
    "cpp_missing": {"es": "Instala g++ o clang++ y pulsa Reintentar.", "en": "Install g++ or clang++ and select Retry."},
    "java_missing": {"es": "Instala un JDK 17 o posterior y pulsa Reintentar.", "en": "Install JDK 17 or later and select Retry."},
    "compiled_ready": {"es": "El compilador y la ejecución aislada funcionan.", "en": "Compilation and isolated execution work."},
    "compiled_input": {"es": "Se esperaba un lenguaje compilado y casos dentro de los límites.", "en": "Expected a compiled language and test cases within the limits."},
    "compiled_busy": {"es": "El runner está ocupado. Inténtalo de nuevo.", "en": "The runner is busy. Try again."},
    "compiled_unavailable": {"es": "El runner no está disponible. Revisa el diagnóstico.", "en": "The runner is unavailable. Check the diagnostic report."},
    "compiled_timeout": {"es": "Tiempo agotado.", "en": "Time limit exceeded."},
    "compiled_output": {"es": "Salida cortada: supera 64 KiB.", "en": "Output truncated: exceeds 64 KiB."},
    "compiled_exit": {"es": "El proceso terminó con código {exit_code}.", "en": "The process exited with code {exit_code}."},
    "compiled_compile": {"es": "El código no compiló.", "en": "The code did not compile."},
    "java_class_name": {"es": "La clase pública de Java debe llamarse Main.", "en": "The public Java class must be named Main."},
    "profile_read": {"es": "No se pudo leer el perfil.", "en": "Could not read the profile."},
    "ai_key_file_read": {
        "es": "No se pudo leer claves.env de forma segura. Revisa sus permisos antes de continuar.",
        "en": "Could not safely read claves.env. Check its permissions before continuing.",
    },
    "ai_keyring_save": {
        "es": "No se pudo confirmar el guardado en el llavero del sistema. Pulsa Volver a detectar e inténtalo de nuevo.",
        "en": "Could not confirm the save in the system keyring. Select Detect again and retry.",
    },
    "ai_keyring_delete": {
        "es": "No se pudo borrar del llavero del sistema; desbloquéalo y vuelve a intentarlo.",
        "en": "Could not delete from the system keyring. Unlock it and try again.",
    },
    "profile_save": {"es": "No se pudo guardar el perfil.", "en": "Could not save the profile."},
    "invalid_request": {"es": "Petición inválida.", "en": "Invalid request."},
    "ai_connection_busy": {"es": "Hay una conexión de IA en curso.", "en": "An AI connection is already in progress."},
    "not_found": {"es": "No existe ese recurso.", "en": "Resource not found."},
    "notebook_changed": {"es": "El cuaderno cambió mientras se escribían las tarjetas. Vuelve a pedirlas.",
                         "en": "The notebook changed while the cards were written. Ask again."},
    "notebook_empty": {"es": "El cuaderno de este libro está vacío: pregunta o subraya algo primero.",
                       "en": "This book's notebook is empty: ask or highlight something first."},
    "card_not_due": {"es": "Esa tarjeta ya se repasó; vuelve más adelante.",
                     "en": "That card was already reviewed; it comes back later."},
    "too_many_cards": {"es": "Esta ruta ya tiene el máximo de tarjetas de repaso. Borra algunas para añadir más.",
                       "en": "This route already has the most review cards it can keep. Delete some to add more."},
    "highlights_full": {"es": "Este libro ya tiene el máximo de subrayados. Borra alguno para añadir otro.",
                        "en": "This book already has the most highlights allowed. Delete one to add another."},
    "request_error": {"es": "No se pudo completar la petición.", "en": "Could not complete the request."},
    "different_output": {"es": "salida distinta", "en": "different output"},
    "execution_error": {"es": "error", "en": "error"},
    "timeout": {"es": "tiempo agotado", "en": "time limit exceeded"},
}


def resolver(valor, idioma):
    """Return (resolved value, whether another translation was needed)."""
    if not isinstance(valor, dict):
        return valor, False
    if idioma in valor:
        return valor[idioma], False
    return valor.get("en" if idioma == "es" else "es"), True


def content(record, language):
    """Resolve a public record, carrying fallback flags up through its children."""
    result = {}
    missing = False
    for key, value in record.items():
        if key in TEXT_FIELDS:
            value, fallback = resolver(value, language)
            missing |= fallback
        elif isinstance(value, dict):
            value = content(value, language)
            missing |= value.get("traduccion_faltante", False)
        elif isinstance(value, list):
            value = [content(item, language) if isinstance(item, dict) else item for item in value]
            missing |= any(isinstance(item, dict) and item.get("traduccion_faltante") for item in value)
        result[key] = value
    if missing:
        result["traduccion_faltante"] = True
    return result


def message(code, language, **values):
    return ERRORS[code][language].format(**values)


def instruction(language):
    return f"Write all prose in {LANGUAGES[language]}. Use plain strings, never translation maps."
