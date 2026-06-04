import { useEffect, useState } from "react";
import { Scan, ScanSummary, scansApi, Vulnerability } from "@/services/api";
import { cn } from "@/utils/cn";

const severityClass: Record<string, string> = {
  critical: "bg-red-500/20 text-red-400 border-red-500/30",
  high: "bg-orange-500/20 text-orange-400 border-orange-500/30",
  medium: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
  low: "bg-blue-500/20 text-blue-400 border-blue-500/30",
};

export default function VulnerabilitiesPage() {
  const [scans, setScans] = useState<ScanSummary[]>([]);
  const [selected, setSelected] = useState<string>("");
  const [vulns, setVulns] = useState<Vulnerability[]>([]);

  useEffect(() => {
    scansApi.list().then((r) => {
      setScans(r.data);
      const completed = r.data.find((s) => s.status === "completed");
      if (completed) setSelected(completed.id);
    });
  }, []);

  useEffect(() => {
    if (!selected) return;
    scansApi.get(selected).then((r: { data: Scan }) => setVulns(r.data.vulnerabilities || []));
  }, [selected]);

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Vulnerabilities</h2>
      <select
        value={selected}
        onChange={(e) => setSelected(e.target.value)}
        className="px-4 py-2 bg-charcoal border border-white/10 rounded-lg"
      >
        {scans.map((s) => (
          <option key={s.id} value={s.id}>
            {s.project_name} ({s.status})
          </option>
        ))}
      </select>
      <div className="glass-card overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-charcoal border-b border-white/10">
            <tr>
              <th className="text-left p-4">Severity</th>
              <th className="text-left p-4">Title</th>
              <th className="text-left p-4">Category</th>
              <th className="text-left p-4">File</th>
              <th className="text-left p-4">Line</th>
            </tr>
          </thead>
          <tbody>
            {vulns.map((v) => (
              <tr key={v.id} className="border-b border-white/5 hover:bg-white/5">
                <td className="p-4">
                  <span className={cn("px-2 py-0.5 rounded border text-xs capitalize", severityClass[v.severity])}>
                    {v.severity}
                  </span>
                </td>
                <td className="p-4">{v.title}</td>
                <td className="p-4 text-gray-500">{v.category}</td>
                <td className="p-4 font-mono text-xs">{v.file_path}</td>
                <td className="p-4">{v.line_number}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
