import { useEffect, useRef, useState } from "react";
import { Sidebar } from "../components/Sidebar";
import { FileDropzone } from "../components/FileDropzone";
import { UploadStatusBadge } from "../components/UploadStatusBadge";
import { EventsTable } from "../components/EventsTable";
import { apiClient } from "../api/client";
import type { LogEventPage, LogType, LogUpload } from "../types";

const LOG_TYPE_OPTIONS: { value: LogType | ""; label: string }[] = [
  { value: "", label: "Auto-detect from file extension" },
  { value: "windows_evtx", label: "Windows Event Log (.evtx)" },
  { value: "sysmon", label: "Sysmon (.evtx)" },
  { value: "csv", label: "CSV" },
  { value: "json", label: "JSON" },
  { value: "cloudtrail", label: "AWS CloudTrail (JSON)" },
  { value: "azure", label: "Azure Activity Log (JSON)" },
  { value: "txt", label: "Plain text / syslog" },
];

export function Logs() {
  const [uploads, setUploads] = useState<LogUpload[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [logType, setLogType] = useState<LogType | "">("");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [selectedUploadId, setSelectedUploadId] = useState<string | null>(null);
  const [eventPage, setEventPage] = useState<LogEventPage | null>(null);
  const [eventsLoading, setEventsLoading] = useState(false);

  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  async function fetchUploads() {
    const res = await apiClient.get<LogUpload[]>("/logs/uploads");
    setUploads(res.data);
  }

  useEffect(() => {
    fetchUploads();
  }, []);

  // Poll while anything is still pending/processing, so status badges and
  // the dashboard's numbers update without a manual refresh.
  useEffect(() => {
    const hasActiveJob = uploads.some(
      (u) => u.status === "pending" || u.status === "processing"
    );

    if (hasActiveJob && !pollRef.current) {
      pollRef.current = setInterval(fetchUploads, 2000);
    }
    if (!hasActiveJob && pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }

    return () => {
      if (pollRef.current) {
        clearInterval(pollRef.current);
        pollRef.current = null;
      }
    };
  }, [uploads]);

  async function handleUpload() {
    if (!selectedFile) return;
    setUploading(true);
    setError(null);

    const formData = new FormData();
    formData.append("file", selectedFile);
    if (logType) formData.append("log_type", logType);

    try {
      await apiClient.post("/logs/upload", formData);
      setSelectedFile(null);
      setLogType("");
      await fetchUploads();
    } catch (err: any) {
      setError(err.response?.data?.detail ?? "Upload failed. Try a different file.");
    } finally {
      setUploading(false);
    }
  }

  async function openUpload(uploadId: string) {
    setSelectedUploadId(uploadId);
    setEventsLoading(true);
    try {
      const res = await apiClient.get<LogEventPage>(`/logs/uploads/${uploadId}/events`);
      setEventPage(res.data);
    } finally {
      setEventsLoading(false);
    }
  }

  const selectedUpload = uploads.find((u) => u.id === selectedUploadId) ?? null;

  return (
    <div className="flex h-screen bg-ink-950">
      <Sidebar />

      <main className="flex-1 overflow-y-auto px-8 py-8">
        <header className="mb-8">
          <p className="font-mono text-xs uppercase tracking-wide text-mist-500">
            Log ingestion
          </p>
          <h1 className="font-display text-2xl font-semibold text-mist-100">
            Upload logs
          </h1>
        </header>

        <section className="mb-8 grid grid-cols-1 gap-4 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <FileDropzone
              onFileSelected={setSelectedFile}
              selectedFileName={selectedFile?.name ?? null}
            />
          </div>

          <div className="flex flex-col gap-3">
            <label className="flex flex-col gap-1.5">
              <span className="text-sm text-mist-300">Log type</span>
              <select
                value={logType}
                onChange={(e) => setLogType(e.target.value as LogType | "")}
                className="rounded-md border border-ink-600 bg-ink-800 px-3 py-2 text-sm text-mist-100 outline-none focus:border-phosphor"
              >
                {LOG_TYPE_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </label>

            <button
              onClick={handleUpload}
              disabled={!selectedFile || uploading}
              className="rounded-md bg-phosphor px-4 py-2 text-sm font-semibold text-ink-950 transition hover:bg-phosphor-bright disabled:opacity-50"
            >
              {uploading ? "Uploading…" : "Upload"}
            </button>

            {error && (
              <p className="rounded-md border border-signal-critical/30 bg-signal-critical/10 px-3 py-2 text-sm text-signal-critical">
                {error}
              </p>
            )}
          </div>
        </section>

        <section className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="rounded-lg border border-ink-700 bg-ink-800 p-5">
            <p className="mb-4 font-mono text-xs uppercase tracking-wide text-mist-500">
              Uploads
            </p>

            {uploads.length === 0 ? (
              <p className="text-sm text-mist-500">
                Nothing uploaded yet — drop a log file above to get started.
              </p>
            ) : (
              <ul className="flex flex-col gap-1">
                {uploads.map((upload) => (
                  <li key={upload.id}>
                    <button
                      onClick={() => openUpload(upload.id)}
                      className={`flex w-full items-center justify-between rounded-md px-3 py-2 text-left text-sm transition hover:bg-ink-700 ${
                        selectedUploadId === upload.id ? "bg-ink-700" : ""
                      }`}
                    >
                      <span className="min-w-0 flex-1 truncate text-mist-100">
                        {upload.filename}
                      </span>
                      <span className="ml-3 shrink-0 font-mono text-xs text-mist-500">
                        {upload.event_count > 0 ? `${upload.event_count} events` : ""}
                      </span>
                      <span className="ml-3 shrink-0">
                        <UploadStatusBadge status={upload.status} />
                      </span>
                    </button>
                    {upload.status === "failed" && upload.error_message && (
                      <p className="px-3 pb-1 text-xs text-signal-critical">
                        {upload.error_message}
                      </p>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="rounded-lg border border-ink-700 bg-ink-800 p-5">
            <p className="mb-4 font-mono text-xs uppercase tracking-wide text-mist-500">
              {selectedUpload ? `Events — ${selectedUpload.filename}` : "Events"}
            </p>

            {!selectedUploadId && (
              <p className="text-sm text-mist-500">
                Select an upload on the left to see its parsed events.
              </p>
            )}

            {selectedUploadId && eventsLoading && (
              <p className="text-sm text-mist-500">Loading events…</p>
            )}

            {selectedUploadId && !eventsLoading && eventPage && (
              <EventsTable events={eventPage.items} />
            )}
          </div>
        </section>
      </main>
    </div>
  );
}
