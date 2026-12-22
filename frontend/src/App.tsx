import { useEffect, useState } from "react";

import { deleteDocument, listDocuments, uploadDocument, processDocument } from "./api";
import { SearchPanel } from "./components/SearchPanel";
import { DocumentList } from "./components/DocumentList";
import { UploadForm } from "./components/UploadForm";
import type { DocumentRecord } from "./types";

function messageFrom(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

export default function App() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listDocuments()
      .then(setDocuments)
      .catch((err) => setError(messageFrom(err)))
      .finally(() => setLoading(false));
  }, []);

  async function handleUpload(file: File) {
    setError(null);
    try {
      const created = await uploadDocument(file);
      setDocuments((current) => [created, ...current]);
    } catch (err) {
      setError(messageFrom(err));
    }
  }

  async function handleProcess(id: string) {
    setError(null);
    try {
      const updated = await processDocument(id);
      setDocuments((current) =>
        current.map((doc) => (doc.id === updated.id ? updated : doc)),
      );
    } catch (err) {
      setError(messageFrom(err));
    }
  }

  async function handleDelete(id: string) {
    if (!window.confirm("Delete this document?")) {
      return;
    }
    setError(null);
    try {
      await deleteDocument(id);
      setDocuments((current) => current.filter((doc) => doc.id !== id));
    } catch (err) {
      setError(messageFrom(err));
    }
  }

  return (
    <main className="app">
      <header>
        <h1>Document Intelligence</h1>
        <p className="subtitle">Upload PDFs to build your searchable library.</p>
      </header>

      <section className="card">
        <h2>Search</h2>
        <SearchPanel documents={documents} />
      </section>

      <section className="card">
        <h2>Upload</h2>
        <UploadForm onUpload={handleUpload} />
      </section>

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      <section className="card">
        <h2>Documents</h2>
        {loading ? (
          <p className="empty">Loading…</p>
        ) : (
          <DocumentList documents={documents} onDelete={handleDelete} onProcess={handleProcess}/>
        )}
      </section>
    </main>
  );
}