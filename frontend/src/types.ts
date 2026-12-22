export type DocumentStatus = "pending" | "processing" | "completed" | "failed";

export interface DocumentRecord {
    id: string;
    filename: string;
    content_type: string;
    size_bytes: number;
    status: DocumentStatus;
    created_at: string;
    updated_at: string;
    error_message: string | null;
}

export interface SearchResult {
    chunk_id: string;
    document_id: string;
    filename: string;
    page_number: number;
    chunk_index: number;
    content: string;
    score: number;
}