import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Download, FileText } from "lucide-react";
import ScoreGauge from "@/components/ScoreGauge";
import { Scan, scansApi } from "@/services/api";

export default function ScanResultsPage() {
  const { scanId } = useParams();
  const [scan, setScan] = useState<Scan | null>(null);

  useEffect(() => {
    if (scanId) scansApi.get(scanId).then((r) => setScan(r.data));
  }, [scanId]);

  const exportPdf = async () => {
    if (!scanId) return;
    const { data } = await scansApi.exportPdf(scanId);
    const url = URL.createObjectURL(data);
    const a = document.createElement("a");
    a.href = url;
    a.download = `sentinel-report-${scanId}.pdf`;
    a.click();
  };

  const exportCsv = async () => {
    if (!scanId) return;
    const { data } = await scansApi.exportCsv(scanId);
    const url = URL.createObjectURL(new Blob([data]));
    const a = document.createElement("a");
    a.href = url;
    a.download = `vulnerabilities-${scanId}.csv`;
    a.click();
  };

  if (!scan) return <p className="text-gray-500">Loading scan...</p>;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <h2 className="text-2xl font-bold">{scan.project_name}</h2>
          <p className="text-gray-500 capitalize">Status: {scan.status}</p>
        </div>
        <div className="flex gap-2">
          <button onClick={exportPdf} className="btn-ghost flex items-center gap-2">
            <FileText className="w-4 h-4" /> PDF Report
          </button>
          <button onClick={exportCsv} className="btn-ghost flex items-center gap-2">
            <Download className="w-4 h-4" /> CSV Export
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <ScoreGauge score={scan.security_score ?? 0} label="Current Score" />
        <ScoreGauge score={scan.score_after_fix ?? scan.security_score ?? 0} label="After SQLi Fixes" />
      </div>

      {scan.missing_controls && scan.missing_controls.length > 0 && (
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-3">Missing Controls</h3>
          <ul className="space-y-1 text-sm text-gray-400">
            {scan.missing_controls.map((c, i) => (
              <li key={i}>• {c}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4">Auto-Fixable SQL Injection</h3>
        {scan.vulnerabilities?.filter((v) => v.auto_fixable).map((v) => (
          <div key={v.id} className="mb-6 border border-white/10 rounded-lg p-4">
            <p className="text-red-400 font-mono text-sm mb-2">{v.code_snippet}</p>
            <p className="text-green-400 font-mono text-sm whitespace-pre-wrap">{v.fixed_code}</p>
          </div>
        )) || <p className="text-gray-500">No auto-fixable issues in this scan.</p>}
      </div>

      <Link to="/vulnerabilities" className="text-electric text-sm">
        View all vulnerabilities →
      </Link>
    </div>
  );
}
