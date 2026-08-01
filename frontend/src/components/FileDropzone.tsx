import { useRef, useState, type DragEvent } from "react";
import { UploadCloud } from "lucide-react";

interface FileDropzoneProps {
  onFileSelected: (file: File) => void;
  selectedFileName: string | null;
}

export function FileDropzone({ onFileSelected, selectedFileName }: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  function handleDrop(e: DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) onFileSelected(file);
  }

  return (
    <div
      onClick={() => inputRef.current?.click()}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      className={`flex cursor-pointer flex-col items-center justify-center gap-2 rounded-lg border-2 border-dashed px-6 py-10 text-center transition ${
        dragging ? "border-phosphor bg-ink-800" : "border-ink-600 bg-ink-900"
      }`}
    >
      <UploadCloud size={28} className={dragging ? "text-phosphor" : "text-mist-500"} />
      {selectedFileName ? (
        <p className="text-sm text-mist-100">{selectedFileName}</p>
      ) : (
        <>
          <p className="text-sm text-mist-300">
            Drop a log file here, or click to browse
          </p>
          <p className="font-mono text-xs text-mist-700">
            EVTX · Sysmon · CSV · JSON · TXT · CloudTrail · Azure — up to 25 MB
          </p>
        </>
      )}
      <input
        ref={inputRef}
        type="file"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) onFileSelected(file);
        }}
      />
    </div>
  );
}
