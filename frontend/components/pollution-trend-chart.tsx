"use client";

import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceDot,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { TrendPoint } from "@/lib/types";


type PollutionTrendChartProps = {
  points: TrendPoint[];
};

type PollutantConfig = {
  pollutant: string;
  key: "pm25" | "co" | "no2";
  color: string;
};

type SeriesRow = {
  timestamp: string;
  pm25: number | null;
  co: number | null;
  no2: number | null;
};


const pollutantConfig: PollutantConfig[] = [
  { pollutant: "PM2.5", key: "pm25", color: "#0f766e" },
  { pollutant: "CO", key: "co", color: "#0f7bdc" },
  { pollutant: "NO2", key: "no2", color: "#169b62" },
];


function formatTrendTick(timestamp: string) {
  const date = new Date(timestamp);
  return date.toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}


function buildSeries(points: TrendPoint[]) {
  const map = new Map<string, SeriesRow>();

  points.forEach((point) => {
    const key = point.timestamp;
    const row =
      map.get(key) ??
      {
        timestamp: key,
        pm25: null,
        co: null,
        no2: null,
      };

    if (point.pollutant === "PM2.5") {
      row.pm25 = point.value;
    }
    if (point.pollutant === "CO") {
      row.co = point.value;
    }
    if (point.pollutant === "NO2") {
      row.no2 = point.value;
    }

    map.set(key, row);
  });

  return Array.from(map.values()).sort(
    (left, right) => new Date(left.timestamp).getTime() - new Date(right.timestamp).getTime(),
  );
}


export function PollutionTrendChart({ points }: PollutionTrendChartProps) {
  const series = buildSeries(points);
  const anomalies = points.filter((point) => point.is_anomaly).slice(-24);
  const maxValue = Math.max(0, ...points.map((point) => point.value));
  const yAxisMax = maxValue <= 25 ? 30 : Math.ceil(maxValue * 1.1 / 10) * 10;

  return (
    <>
      <div className="chart-frame" style={{ height: 400 }}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={series} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
            <CartesianGrid stroke="rgba(88,112,127,0.18)" vertical={false} />
            <XAxis
              dataKey="timestamp"
              tick={{ fill: "#58707f", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
              minTickGap={24}
              tickFormatter={formatTrendTick}
            />
            <YAxis
              domain={[0, yAxisMax]}
              tick={{ fill: "#58707f", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
              tickCount={6}
            />
            <Tooltip
              labelFormatter={(value) => new Date(String(value)).toLocaleString()}
              contentStyle={{
                borderRadius: 18,
                border: "1px solid rgba(15,118,110,0.12)",
                boxShadow: "0 18px 44px rgba(15,23,42,0.12)",
                background: "rgba(255,255,255,0.96)",
              }}
            />
            {pollutantConfig.map(({ pollutant, key, color }) => (
              <Line
                key={pollutant}
                type="monotone"
                dataKey={key}
                name={pollutant}
                stroke={color}
                strokeWidth={3}
                dot={false}
                activeDot={{ r: 5 }}
                connectNulls
              />
            ))}
            {anomalies.map((point) => (
              <ReferenceDot
                key={`${point.pollutant}-${point.timestamp}`}
                x={point.timestamp}
                y={point.value}
                r={4}
                fill="#db3f4a"
                stroke="white"
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="legend-inline">
        <div className="legend-chip">
          <span className="legend-swatch" style={{ background: "#0f766e" }} />
          PM2.5
        </div>
        <div className="legend-chip">
          <span className="legend-swatch" style={{ background: "#0f7bdc" }} />
          CO
        </div>
        <div className="legend-chip">
          <span className="legend-swatch" style={{ background: "#169b62" }} />
          NO2
        </div>
        <div className="legend-chip">
          <span className="legend-swatch" style={{ background: "#db3f4a" }} />
          Threshold anomaly
        </div>
      </div>
    </>
  );
}
