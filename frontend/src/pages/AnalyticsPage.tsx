import { useEffect, useState } from "react";
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from "recharts";
import { Scan, scansApi } from "@/services/api";

export default function AnalyticsPage() {
  const [scan, setScan] = useState<Scan | null>(null);

  useEffect(() => {
    scansApi.list().then((r) => {
      const latest = r.data.find((s) => s.status === "completed");
      if (latest) scansApi.get(latest.id).then((res) => setScan(res.data));
    });
  }, []);

  const radarData = scan?.category_scores
    ? Object.entries(scan.category_scores).map(([key, val]) => ({
        category: key.replace(/_/g, " "),
        score: (val as { score: number }).score,
        fullMark: 100,
      }))
    : [
        { category: "Authentication", score: 45, fullMark: 100 },
        { category: "Authorization", score: 60, fullMark: 100 },
        { category: "Input Security", score: 30, fullMark: 100 },
        { category: "API Security", score: 55, fullMark: 100 },
        { category: "Secrets", score: 20, fullMark: 100 },
      ];

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Security Score Analytics</h2>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Category Breakdown</h3>
          <ResponsiveContainer width="100%" height={320}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="#374151" />
              <PolarAngleAxis dataKey="category" tick={{ fill: "#9ca3af", fontSize: 11 }} />
              <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: "#6b7280" }} />
              <Radar name="Score" dataKey="score" stroke="#1e90ff" fill="#1e90ff" fillOpacity={0.4} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
        <div className="glass-card p-6 space-y-4">
          <h3 className="font-semibold">Weighted Categories</h3>
          {scan?.category_scores &&
            Object.entries(scan.category_scores).map(([key, val]) => {
              const v = val as { weight: number; score: number; issue_count: number };
              return (
                <div key={key}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="capitalize">{key.replace(/_/g, " ")}</span>
                    <span className="text-electric">{v.score}% (weight {v.weight})</span>
                  </div>
                  <div className="h-2 bg-charcoal rounded-full overflow-hidden">
                    <div className="h-full bg-electric" style={{ width: `${v.score}%` }} />
                  </div>
                  <p className="text-xs text-gray-500 mt-0.5">{v.issue_count} issues</p>
                </div>
              );
            })}
        </div>
      </div>
    </div>
  );
}
