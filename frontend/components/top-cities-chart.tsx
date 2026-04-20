"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { TopPollutedCity } from "@/lib/types";


type TopCitiesChartProps = {
  cities: TopPollutedCity[];
};


function barColor(riskLevel: string) {
  if (riskLevel === "High") {
    return "#db3f4a";
  }
  if (riskLevel === "Moderate") {
    return "#c28710";
  }
  return "#169b62";
}


function formatCityLabel(city: string) {
  if (city.length <= 22) {
    return city;
  }
  return `${city.slice(0, 22)}...`;
}


export function TopCitiesChart({ cities }: TopCitiesChartProps) {
  const ranked = [...cities].sort((left, right) => right.score - left.score);
  const chartHeight = Math.max(360, ranked.length * 54);

  return (
    <div className="chart-frame" style={{ height: chartHeight }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={ranked} layout="vertical" margin={{ top: 8, right: 40, left: 18, bottom: 0 }}>
          <CartesianGrid stroke="rgba(88,112,127,0.18)" horizontal={false} />
          <XAxis type="number" tick={{ fill: "#58707f", fontSize: 11 }} axisLine={false} tickLine={false} />
          <YAxis
            type="category"
            dataKey="city"
            width={210}
            tick={{ fill: "#58707f", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            tickFormatter={formatCityLabel}
            interval={0}
            tickMargin={10}
          />
          <Tooltip
            formatter={(value: number | string) => [`${Number(value).toFixed(2)}`, "Impact score"]}
            labelFormatter={(value) => String(value)}
            contentStyle={{
              borderRadius: 18,
              border: "1px solid rgba(15,118,110,0.12)",
              boxShadow: "0 18px 44px rgba(15,23,42,0.12)",
              background: "rgba(255,255,255,0.96)",
            }}
          />
          <Bar dataKey="score" radius={[0, 18, 18, 0]} barSize={28} minPointSize={6}>
            <LabelList
              dataKey="score"
              position="right"
              formatter={(value: number | string) => Number(value).toFixed(1)}
              style={{ fill: "#102a33", fontSize: 11, fontWeight: 700 }}
            />
            {ranked.map((entry) => (
              <Cell key={entry.city} fill={barColor(entry.risk_level)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
