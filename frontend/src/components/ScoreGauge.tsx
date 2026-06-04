import { PieChart, Pie, Cell, ResponsiveContainer } from "recharts";

interface Props {
  score: number;
  label?: string;
  size?: number;
}

export default function ScoreGauge({ score, label = "Security Score", size = 200 }: Props) {
  const data = [
    { value: score, color: score >= 70 ? "#22c55e" : score >= 40 ? "#eab308" : "#ef4444" },
    { value: 100 - score, color: "#2d333b" },
  ];

  const color = score >= 70 ? "text-green-400" : score >= 40 ? "text-yellow-400" : "text-red-400";

  return (
    <div className="glass-card p-6 flex flex-col items-center">
      <p className="text-sm text-gray-400 mb-2">{label}</p>
      <div style={{ width: size, height: size / 2 + 20 }}>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="90%"
              startAngle={180}
              endAngle={0}
              innerRadius={60}
              outerRadius={80}
              dataKey="value"
              stroke="none"
            >
              {data.map((entry, i) => (
                <Cell key={i} fill={entry.color} />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>
      </div>
      <span className={cnScore(color, score)}>{Math.round(score)}</span>
      <span className="text-gray-500 text-sm">/ 100</span>
    </div>
  );
}

function cnScore(color: string, score: number) {
  return `text-4xl font-bold -mt-16 ${color}`;
}
