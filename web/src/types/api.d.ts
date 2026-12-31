// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

export interface ApiOptions {
  metodo?: string;
  cuerpo?: unknown;
  crudo?: BodyInit;
  tipo?: string;
  keepalive?: boolean;
}

export type Api = <T = unknown>(path: string, options?: ApiOptions) => Promise<T>;

export interface AIStatus {
  proveedor: string | null;
  proveedores?: string[];
  disponible: boolean;
  motivo: string;
}

export interface CompilerStatus {
  estado: "ok" | "aviso" | "falta";
  codigo?: string;
  rustc_instalado?: boolean;
}

export interface Status {
  ia: AIStatus;
  comprobaciones: Record<"rust" | "cpp" | "java", CompilerStatus>;
}

export interface Environment {
  python: string;
  rust: string;
  cpp: string;
  java: string;
  ia: string;
  rust_detalle?: string;
}

export interface Profile {
  idioma: string;
  buscar_actualizaciones: boolean;
  animaciones: boolean;
  animaciones_elegidas?: boolean;
  recorrido_visto: boolean;
  version: string;
  escritorio: boolean;
  terminal_en_app: boolean;
}

export interface RouteSummary {
  id: string;
  lenguaje: string | null;
  titulo: string;
  fuente?: string;
  hechas: number;
  unidades: number;
}

export interface Routes {
  activa: string | null;
  rutas: RouteSummary[];
}

export type UnitState = "pendiente" | "en_curso" | "hecha";

export interface UnitChallenge {
  origen: "libro" | "generado" | null;
  id: string;
  titulo: string;
  dificultad: string;
  intentos: number;
  aprobado: boolean;
}

export interface Unit {
  id: string;
  numero: number;
  titulo: string;
  parte: string;
  resumen: string;
  temas: string[];
  practica: string[];
  pagina?: number | null;
  estado: UnitState;
  tiene_leccion: boolean;
  retos: UnitChallenge[];
}

export interface RouteMap {
  id: string;
  titulo: string;
  descripcion: string;
  lenguaje: string | null;
  fuente: { tipo?: string; titulo?: string; tema?: string; formato?: string };
  con_retos: boolean;
  tiene_libro: boolean;
  actual: number | null;
  meta: number | null;
  paginas: Record<string, number>;
  repaso: { total: number; pendientes: number; proxima: string | null };
  unidades: Unit[];
  debiles: {
    errores: { tipo: string; veces: number }[];
    temas: { tema: string; fallos: number }[];
  };
}

export interface ChallengeSummary {
  id: string;
  titulo: string;
  unidad: number;
  dificultad: string;
  aprobado: boolean;
}

export interface Challenge {
  id: string;
  titulo: string;
  ruta: string;
  unidad: number;
  unidad_titulo: string;
  lenguaje: string | null;
  dificultad: string;
  tema: string;
  enunciado: string;
  codigo_inicial: string;
  lineas_bloqueadas?: number[];
  pistas: string[];
  casos: { entrada: string[]; salida_esperada: string }[];
}

export interface BookChapter {
  url: string;
  links: string[];
}

export interface BookSection {
  indice: number;
  titulo: string;
  pagina: number | null;
}

export interface Lesson {
  markdown: string;
  traduccion_faltante?: boolean;
}
