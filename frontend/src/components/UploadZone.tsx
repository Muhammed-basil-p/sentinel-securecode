import { useEffect, useRef, useState } from "react";
import { Upload, Loader2 } from "lucide-react";
import { scansApi } from "@/services/api";
import { useScanWebSocket } from "@/hooks/useScanWebSocket";

interface Props {
  onComplete: (scanId: string) => void;
}

export default function UploadZone({ onComplete }: Props) {
  const [projectName, setProjectName] = useState("");
  const [uploading, setUploading] = useState(false);
  const [activeScanId, setActiveScanId] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const { progress, status, complete, failed } = useScanWebSocket(activeScanId);

  const handleFile = async (file: File) => {
    if (!projectName.trim()) {
      alert("Enter a project name");
      return;
    }
    setUploading(true);
    try {
      const { data } = await scansApi.upload(file, projectName);
      setActiveScanId(data.id);
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string | { msg?: string }[] } } };
      const detail = err.response?.data?.detail;
      const message =
        typeof detail === "string"
          ? detail
          : Array.isArray(detail)
            ? detail.map((d) => d.msg).filter(Boolean).join(", ")
            : "Upload failed";
      alert(message);
      setUploading(false);
    }
  };

  useEffect(() => {
    if (!activeScanId) return;
    if (complete) {
      onComplete(activeScanId);
      setUploading(false);
      setActiveScanId(null);
      return;
    }
    if (failed) {
      setUploading(false);
      setActiveScanId(null);
    }
  }, [complete, failed, activeScanId, onComplete]);

  return (
    <div className="glass-card p-8 border-dashed border-2 border-electric/30">
      <input
        ref={inputRef}
        type="file"
        accept=".zip"
        className="hidden"
        onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
      />
      {uploading ? (
        <div className="text-center">
          <Loader2 className="w-10 h-10 text-electric animate-spin mx-auto mb-4" />
          <p className="text-electric font-medium">{status || "Scanning..."}</p>
          <div className="mt-4 h-2 bg-charcoal rounded-full overflow-hidden max-w-md mx-auto">
            <div
              className="h-full bg-electric transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
          <p className="text-sm text-gray-500 mt-2">{progress}%</p>
        </div>
      ) : (
        <>
          <Upload className="w-12 h-12 text-electric mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-center mb-2">Upload Source Code ZIP</h3>
          <p className="text-sm text-gray-500 text-center mb-4">
            Python, JavaScript, React, HTML/CSS supported
          </p>
          <input
            type="text"
            placeholder="Project name"
            value={projectName}
            onChange={(e) => setProjectName(e.target.value)}
            className="w-full max-w-sm mx-auto block mb-4 px-4 py-2 bg-charcoal border border-white/10 rounded-lg"
          />
          <button
            className="btn-primary mx-auto block"
            onClick={() => inputRef.current?.click()}
          >
            Select ZIP File
          </button>
        </>
      )}
    </div>
  );
}
