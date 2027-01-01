import type { ExecutionResult } from "@/types";

const PYODIDE_VERSION = "0.27.5";
const PYODIDE_INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const PYODIDE_SCRIPT_URL = `${PYODIDE_INDEX_URL}pyodide.js`;
const MAX_OUTPUT_CHARS = 4000;

interface PyodideInterface {
  loadPackage: (packages: string | string[]) => Promise<void>;
  globals: {
    set: (name: string, value: unknown) => void;
    delete: (name: string) => void;
  };
  runPythonAsync: (code: string) => Promise<unknown>;
}

declare global {
  interface Window {
    loadPyodide?: (options: { indexURL: string }) => Promise<PyodideInterface>;
  }
}

let pyodidePromise: Promise<PyodideInterface> | null = null;
let sqliteLoaded = false;

function loadScript(src: string): Promise<void> {
  return new Promise((resolve, reject) => {
    const existing = document.querySelector<HTMLScriptElement>(`script[src="${src}"]`);
    if (existing) {
      if (window.loadPyodide) {
        resolve();
        return;
      }
      existing.addEventListener("load", () => resolve(), { once: true });
      existing.addEventListener("error", () => reject(new Error("Impossible de charger le moteur Python (Pyodide).")), {
        once: true,
      });
      return;
    }
    const script = document.createElement("script");
    script.src = src;
    script.async = true;
    script.crossOrigin = "anonymous";
    script.onload = () => resolve();
    script.onerror = () => reject(new Error("Impossible de charger le moteur Python (Pyodide)."));
    document.head.appendChild(script);
  });
}

async function getPyodide(): Promise<PyodideInterface> {
  if (!pyodidePromise) {
    pyodidePromise = (async () => {
      await loadScript(PYODIDE_SCRIPT_URL);
      if (!window.loadPyodide) {
        throw new Error("Le moteur Python (Pyodide) n'a pas pu s'initialiser.");
      }
      return window.loadPyodide({ indexURL: PYODIDE_INDEX_URL });
    })().catch((error) => {
      pyodidePromise = null;
      throw error;
    });
  }
  return pyodidePromise;
}

const PYTHON_RUNNER = `
import contextlib, io, json, traceback

_stdout_buf = io.StringIO()
_stderr_buf = io.StringIO()
_exit_code = 0
_namespace = {"__name__": "__main__"}

with contextlib.redirect_stdout(_stdout_buf), contextlib.redirect_stderr(_stderr_buf):
    try:
        exec(_dq_code, _namespace)
    except SystemExit as _e:
        _exit_code = _e.code if isinstance(_e.code, int) else (0 if _e.code is None else 1)
    except Exception:
        traceback.print_exc()
        _exit_code = 1

json.dumps({
    "exit_code": _exit_code,
    "stdout": _stdout_buf.getvalue(),
    "stderr": _stderr_buf.getvalue(),
})
`;

const SQL_RUNNER = `
import json, sqlite3

_exit_code = 0
_stdout = ""
_stderr = ""
try:
    _conn = sqlite3.connect(":memory:")
    _cursor = _conn.execute(_dq_code)
    _rows = _cursor.fetchall() if _cursor.description else []
    _columns = [d[0] for d in _cursor.description] if _cursor.description else []
    _stdout = json.dumps({"columns": _columns, "rows": _rows}, ensure_ascii=False, default=str) + "\\n"
    _conn.close()
except Exception as _error:
    _stderr = str(_error) + "\\n"
    _exit_code = 1

json.dumps({
    "exit_code": _exit_code,
    "stdout": _stdout,
    "stderr": _stderr,
})
`;

export async function executeInBrowser(language: "python" | "sql", code: string): Promise<ExecutionResult> {
  const started = performance.now();
  const pyodide = await getPyodide();

  if (language === "sql" && !sqliteLoaded) {
    await pyodide.loadPackage("sqlite3");
    sqliteLoaded = true;
  }

  pyodide.globals.set("_dq_code", code);
  try {
    const raw = await pyodide.runPythonAsync(language === "sql" ? SQL_RUNNER : PYTHON_RUNNER);
    const parsed = JSON.parse(String(raw)) as { exit_code: number; stdout: string; stderr: string };
    return {
      exit_code: parsed.exit_code,
      stdout: parsed.stdout.slice(-MAX_OUTPUT_CHARS),
      stderr: parsed.stderr.slice(-MAX_OUTPUT_CHARS),
      duration_ms: Math.round(performance.now() - started),
    };
  } finally {
    pyodide.globals.delete("_dq_code");
  }
}
