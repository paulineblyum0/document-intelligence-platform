import type { DocumentRecord } from "../types";

interface DocumentListProps {
  documents: DocumentRecord[];
  onDelete: (id: string) => void;
}

function formatSize(bytes: number): string {
  if (bytes < 1024) {
    return `${bytes} B`;
  }
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function DocumentList({ documents, onDelete }: DocumentListProps) {
  if (documents.length === 0) {
    return <p className="empty">No documents yet. Upload a PDF to get started.</p>;
  }

  return (
    <table className="documents">
      <thead>
        <tr>
          <th>Filename</th>
          <th>Size</th>
          <th>Status</th>
          <th>Uploaded</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {documents.map((doc) => (
          <tr key={doc.id}>
            <td>{doc.filename}</td>
            <td>{formatSize(doc.size_bytes)}</td>
            <td>
              <span className={`status status-${doc.status}`}>{doc.status}</span>
            </td>
            <td>{new Date(doc.created_at).toLocaleString()}</td>
            <td>
              <button className="delete" onClick={() => onDelete(doc.id)}>
                Delete
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}