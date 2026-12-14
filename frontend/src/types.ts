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