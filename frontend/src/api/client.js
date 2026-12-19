const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "/api"
).replace(/\/$/, "");

export async function request(path, options = {}) {

  const headers = new Headers(options.headers || {});

  let body = options.body;

  if (body != null && !(body instanceof FormData)) {

    if (typeof body === "object") {
      body = JSON.stringify(body);
    }

    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers,
    body
  });

  const text = await response.text();

  let data;

  try {
    data = JSON.parse(text);
  } catch {
    data = text;
  }

  if (!response.ok) {

    const detail = data?.detail;

    throw new Error(
      typeof detail === "string"
        ? detail
        : detail
          ? JSON.stringify(detail)
          : `API request failed (${response.status})`
    );
  }

  return data;
}
