import { useState, type FormEvent } from "react";

interface UploadFormProps {
  onUpload: (file: File) => Promise<void>;
}

export function UploadForm({ onUpload }: UploadFormProps) {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) {
      return;
    }
    const form = event.currentTarget;
    setUploading(true);
    try {
      await onUpload(file);
      setFile(null);
      form.reset();
    } finally {
      setUploading(false);
    }
  }

  return (
    <form className="upload-form" onSubmit={handleSubmit}>
      <input
        type="file"
        accept="application/pdf,.pdf"
        onChange={(event) => setFile(event.target.files?.[0] ?? null)}
      />
      <button type="submit" disabled={!file || uploading}>
        {uploading ? "Uploading…" : "Upload"}
      </button>
    </form>
  );
}