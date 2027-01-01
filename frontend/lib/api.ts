const configuredApiUrl = process.env.NEXT_PUBLIC_API_URL;

function shouldUseApiProxy(value: string | undefined) {
  if (!value || value.startsWith("/")) return true;
  try {
    return ["localhost", "127.0.0.1"].includes(new URL(value).hostname);
  } catch {
    return false;
  }
}

const API_URL = shouldUseApiProxy(configuredApiUrl) ? "/api" : (configuredApiUrl ?? "/api").replace(/\/$/, "");

const ERROR_DETAILS: Record<string, string> = {
  "Code execution service is unavailable": "L’exécution de code est indisponible. Configurez un executor Docker isolé et activez CODE_EXECUTION_ENABLED=true.",
  "Code execution service is not configured": "L’exécution de code n’est pas configurée. Activez un executor Docker isolé côté serveur.",
  "AI provider is not configured or unavailable": "QUESTY AI est indisponible. Contactez votre administrateur pour configurer la clé Mistral chiffrée de votre compte.",
  "AI provider returned an invalid response": "QUESTY AI a retourné une réponse invalide. Réessayez plus tard.",
  "AI usage quota exceeded": "Le quota d’utilisation IA est atteint. Réessayez plus tard.",
  "Complete the previous lesson before accessing this lesson": "Terminez la leçon précédente pour débloquer cette leçon.",
};

type ApiOptions = {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  token?: string;
  headers?: Record<string, string>;
};

export class ApiError extends Error {
  constructor(message: string, public readonly status: number) {
    super(message);
    this.name = "ApiError";
  }
}

export async function apiFetch<T>(path: string, options: ApiOptions = {}): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json", ...options.headers };
  if (options.token) {
    headers.Authorization = `Bearer ${options.token}`;
  }

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method: options.method ?? "GET",
      headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      "Impossible de contacter l’API DATA QUEST. Vérifiez que le backend est démarré et la configuration NEXT_PUBLIC_API_URL / API_PROXY_TARGET.",
      0,
    );
  }

  const data = (await response.json().catch(() => null)) as (T & { detail?: string }) | null;

  if (!response.ok) {
    const detail = data?.detail;
    throw new ApiError(detail ? ERROR_DETAILS[detail] ?? detail : "La requête a échoué. Vérifiez votre connexion.", response.status);
  }
  return data as T;
}
