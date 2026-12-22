import type { DocumentRecord, SearchResult } from "./types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

async function errorMessage(response: Response): Promise<string> {
    try {
        const body = await response.json();
        if (typeof body.detail === "string") {
            return body.detail;
        }
        if (Array.isArray(body.detail)) {
            return body.detail.map((error: { msg: string }) => error.msg).join("; ");
        }
    } catch {
        // The response body wasn't JSON; fall through to the generic message.
    }
    return `Request failed with status ${response.status}`;
}

export async function listDocuments(): Promise<DocumentRecord[]> {
    const response = await fetch(`${API_URL}/documents`);
    if (!response.ok) {
        throw new Error(await errorMessage(response));
    }
    return response.json();
}

export async function uploadDocument(file: File): Promise<DocumentRecord> {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`${API_URL}/documents/upload`, {
        method: "POST",
        body: formData,
    });
    if (!response.ok) {
        throw new Error(await errorMessage(response));
    }
    return response.json();
}

export async function processDocument(id: string): Promise<DocumentRecord> {
    const response = await fetch(`${API_URL}/documents/${id}/process`, { method: "POST" });
    if (!response.ok) {
        throw new Error(await errorMessage(response));
    }
    return response.json();
}

export async function deleteDocument(id: string): Promise<void> {
    const response = await fetch(`${API_URL}/documents/${id}`, { method: "DELETE" });
    if (!response.ok) {
        throw new Error(await errorMessage(response));
    }
}

export async function searchChunks(query: string, documentId?: string): Promise<SearchResult[]> {
    const params = new URLSearchParams({ q: query });
    if (documentId) {
        params.set("document_id", documentId);
    }

    const response = await fetch(`${API_URL}/search?${params}`);
    if (!response.ok) {
        throw new Error(await errorMessage(response));
    }
    return response.json();
}