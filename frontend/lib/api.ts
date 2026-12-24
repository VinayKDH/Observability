export const apiBaseUrl =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const localApiHeaders = {
  "Content-Type": "application/json",
  "X-Tenant-ID": process.env.NEXT_PUBLIC_TENANT_ID || "tenant-a",
  "X-Role": process.env.NEXT_PUBLIC_LOCAL_ROLE || "admin",
  "X-User-ID": process.env.NEXT_PUBLIC_USER_ID || "local-user",
};

export async function getApi<T>(path: string): Promise<T | null> {
  try {
    const response = await fetch(`${apiBaseUrl}${path}`, {
      headers: localApiHeaders,
      cache: "no-store",
    });
    if (!response.ok) return null;
    return (await response.json()) as T;
  } catch {
    return null;
  }
}
