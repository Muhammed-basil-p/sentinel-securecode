import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Activity, AlertTriangle, FileCode, TrendingUp } from "lucide-react";
import ScoreGauge from "@/components/ScoreGauge";
import UploadZone from "@/components/UploadZone";
import { ScanSummary, scansApi } from "@/services/api";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";

const SEV_COLORS: Record<string, string> = {
  critical: "#ef4444",
  high: "#f97316",
  medium: "#eab308",
  low: "#3b82f6",
  info: "#6b7280",
};

export default function DashboardPage() {
  const [scans, setScans] = useState<ScanSummary[]>([]);
  const navigate = useNavigate();

  const load = () => scansApi.list().then((r) => setScans(r.data));
  useEffect(() => {
    load();
  }, []);

  const latest = scans.find((s) => s.status === "completed");
  const avgScore =
    scans.filter((s) => s.security_score != null).reduce((a, s) => a + (s.security_score || 0), 0) /
      (scans.filter((s) => s.security_score != null).length || 1);

  const severityData = [
    { name: "Critical", value: 3, color: SEV_COLORS.critical },
    { name: "High", value: 8, color: SEV_COLORS.high },
    { name: "Medium", value: 12, color: SEV_COLORS.medium },
    { name: "Low", value: 5, color: SEV_COLORS.low },
  ];

  const improvementData = scans
    .filter((s) => s.security_score != null && s.score_after_fix != null)
    .slice(0, 6)
    .map((s) => ({
      name: s.project_name.slice(0, 12),
      before: s.security_score,
      after: s.score_after_fix,
    }));

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold">Security Operations Center</h2>
        <p className="text-gray-500">Real-time codebase vulnerability analysis</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {[
          { icon: Activity, label: "Total Scans", value: scans.length },
          { icon: FileCode, label: "Files Scanned", value: latest?.file_count ?? 0 },
          { icon: AlertTriangle, label: "Open Issues", value: latest?.vulnerability_count ?? 0 },
          { icon: TrendingUp, label: "Avg Score", value: Math.round(avgScore) || "—" },
        ].map(({ icon: Icon, label, value }) => (
          <div key={label} className="glass-card p-4 flex items-center gap-4">
            <Icon className="w-8 h-8 text-electric" />
            <div>
              <p className="text-xs text-gray-500">{label}</p>
              <p className="text-2xl font-bold">{value}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <ScoreGauge score={latest?.security_score ?? 42} />
        </div>
        <div className="lg:col-span-2 glass-card p-6">
          <h3 className="font-semibold mb-4">SQL Injection Fix — Before vs After</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={improvementData.length ? improvementData : [{ name: "Demo", before: 42, after: 58 }]}>
              <XAxis dataKey="name" stroke="#6b7280" fontSize={12} />
              <YAxis stroke="#6b7280" domain={[0, 100]} />
              <Tooltip contentStyle={{ background: "#252a33", border: "1px solid #333" }} />
              <Bar dataKey="before" fill="#ef4444" name="Before" radius={[4, 4, 0, 0]} />
              <Bar dataKey="after" fill="#1e90ff" name="After Fix" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <UploadZone
        onComplete={(id) => {
          load();
          navigate(`/scans/${id}`);
        }}
      />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Severity Distribution</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie data={severityData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={70} label>
                {severityData.map((e, i) => (
                  <Cell key={i} fill={e.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Improvement Potential</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart
              data={
                latest
                  ? [
                      { cat: "Current", score: latest.security_score },
                      { cat: "Potential", score: latest.score_after_fix },
                    ]
                  : [{ cat: "Current", score: 42 }, { cat: "Potential", score: 58 }]
              }
            >
              <XAxis dataKey="cat" stroke="#6b7280" />
              <YAxis domain={[0, 100]} stroke="#6b7280" />
              <Bar dataKey="score" fill="#1e90ff" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
