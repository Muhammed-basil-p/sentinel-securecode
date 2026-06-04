import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { ScanSummary, scansApi } from "@/services/api";

export default function HistoryPage() {
  const [scans, setScans] = useState<ScanSummary[]>([]);

  useEffect(() => {
    scansApi.list().then((r) => setScans(r.data));
  }, []);

  const trend = [...scans]
    .reverse()
    .filter((s) => s.security_score != null)
    .map((s, i) => ({
      scan: i + 1,
      score: s.security_score,
      project: s.project_name,
    }));

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Historical Scans</h2>
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4">Score Trend Over Time</h3>
        <ResponsiveContainer width="100%" height={240}>
          <LineChart data={trend}>
            <XAxis dataKey="scan" stroke="#6b7280" />
            <YAxis domain={[0, 100]} stroke="#6b7280" />
            <Tooltip contentStyle={{ background: "#252a33", border: "1px solid #333" }} />
            <Line type="monotone" dataKey="score" stroke="#1e90ff" strokeWidth={2} dot={{ fill: "#1e90ff" }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="glass-card overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-charcoal">
            <tr>
              <th className="text-left p-4">Project</th>
              <th className="text-left p-4">Score</th>
              <th className="text-left p-4">After Fix</th>
              <th className="text-left p-4">Issues</th>
              <th className="text-left p-4">Date</th>
              <th className="text-left p-4"></th>
            </tr>
          </thead>
          <tbody>
            {scans.map((s) => (
              <tr key={s.id} className="border-t border-white/5">
                <td className="p-4">{s.project_name}</td>
                <td className="p-4 text-electric">{s.security_score ?? "—"}</td>
                <td className="p-4">{s.score_after_fix ?? "—"}</td>
                <td className="p-4">{s.vulnerability_count ?? 0}</td>
                <td className="p-4 text-gray-500">{new Date(s.created_at).toLocaleString()}</td>
                <td className="p-4">
                  <Link to={`/scans/${s.id}`} className="text-electric hover:underline">
                    Details
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
