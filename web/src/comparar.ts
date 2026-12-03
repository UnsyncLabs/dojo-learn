// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// Comparación de la salida del alumno con la esperada.
export function normalizar(texto: string) {
  const trimmed = texto.replace(/\r\n/g, "\n").split("\n")
    .map((line) => line.replace(/[ \t]+(?![\s\S])/g, ""))
    .join("\n").replace(/\n(?![\s\S])/, "");
  return trimmed ? trimmed.split("\n") : [];
}

// Devuelve { iguales, primeraDiferente (número desde 1 o null), filas }.
// Cada fila: { obtenida, esperada, igual } (null si esa línea no existe).
export function comparar(obtenida: string, esperada: string) {
  const a = normalizar(obtenida);
  const b = normalizar(esperada);
  const filas = [];
  let primeraDiferente: number | null = null;
  for (let i = 0; i < Math.max(a.length, b.length); i++) {
    const obtenida = i < a.length ? a[i] : null;
    const esperada = i < b.length ? b[i] : null;
    const fila = { obtenida, esperada, igual: obtenida !== null && obtenida === esperada };
    if (!fila.igual && primeraDiferente === null) primeraDiferente = i + 1;
    filas.push(fila);
  }
  return { iguales: primeraDiferente === null, primeraDiferente, filas };
}
