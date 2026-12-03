// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// Conversor mínimo de markdown a HTML para los enunciados.
// Entiende: párrafos, listas numeradas y con guiones (anidadas por sangría),
// bloques ``` de código, `código` en línea y **negrita**.
// Todo el texto se escapa antes, así un enunciado no puede meter HTML.

function escapar(texto: string) {
  return texto.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

export function enLinea(texto: string) {
  return escapar(texto)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[\s(])\*([^*\s][^*]*?)\*(?=[\s.,;:!?)]|$)/g, "$1<em>$2</em>");
}

/**
 * @param {string} markdown
 * @param {{runnable?: string}} [options]
 */
export function aHtml(markdown: string, { runnable }: { runnable?: string } = {}) {
  // A leading HTML comment (the author header of lesson files) is not content.
  const lineas = markdown.replace(/\r\n/g, "\n").replace(/^\s*<!--[\s\S]*?-->\s*\n?/, "")
    .split("\n");
  let html = "";
  let parrafo: string[] = [];
  // Pila de listas abiertas: { sangria, etiqueta }.
  const pila: { sangria: number; etiqueta: "ul" | "ol" }[] = [];

  const cerrarParrafo = () => {
    if (parrafo.length) html += `<p>${enLinea(parrafo.join(" "))}</p>`;
    parrafo = [];
  };
  const cerrarListas = (hasta = -1) => {
    while (pila.length && pila[pila.length - 1].sangria > hasta) {
      html += `</li></${pila.pop()!.etiqueta}>`;
    }
  };

  for (let i = 0; i < lineas.length; i++) {
    const linea = lineas[i];

    // Bloque de código: copia literal hasta el ``` de cierre.
    if (linea.trim().startsWith("```")) {
      cerrarParrafo();
      const codigo = [];
      const sangria = linea.indexOf("```");
      for (i++; i < lineas.length && !lineas[i].trim().startsWith("```"); i++) {
        codigo.push(lineas[i].slice(Math.min(sangria, lineas[i].search(/\S|$/))));
      }
      const marker = linea.trim().match(/^```(python|rust|cpp|java) run$/);
      const run = marker && marker[1] === runnable ? " data-run-example" : "";
      html += `<pre${run}><code>${escapar(codigo.join("\n"))}</code></pre>`;
      continue;
    }

    const heading = linea.match(/^(#{1,2})\s+(.+)$/);
    if (heading) {
      cerrarParrafo();
      cerrarListas();
      const tag = `h${heading[1].length}`;
      html += `<${tag}>${enLinea(heading[2])}</${tag}>`;
      continue;
    }

    const item = linea.match(/^(\s*)(\d+\.|-)\s+(.*)$/);
    if (item) {
      cerrarParrafo();
      const sangria = item[1].length;
      const etiqueta = item[2] === "-" ? "ul" : "ol";
      cerrarListas(sangria);
      const tope = pila[pila.length - 1];
      if (tope && tope.sangria === sangria) {
        html += "</li>";
        if (tope.etiqueta !== etiqueta) {   // cambia de tipo al mismo nivel
          html += `</${pila.pop()!.etiqueta}><${etiqueta}>`;
          pila.push({ sangria, etiqueta });
        }
      } else {
        html += `<${etiqueta}>`;
        pila.push({ sangria, etiqueta });
      }
      html += `<li>${enLinea(item[3])}`;
      continue;
    }

    if (linea.trim() === "") {
      cerrarParrafo();
      continue;
    }

    // Línea con sangría dentro de una lista: continúa el elemento actual.
    if (pila.length && /^\s+/.test(linea)) {
      html += " " + enLinea(linea.trim());
      continue;
    }

    cerrarListas();
    parrafo.push(linea.trim());
  }
  cerrarParrafo();
  cerrarListas();
  return html;
}
