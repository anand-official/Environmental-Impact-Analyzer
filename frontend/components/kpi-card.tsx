type KpiCardProps = {
  title: string;
  value: string;
  footnote: string;
  tone: "accent" | "info" | "success" | "warning" | "danger";
};


const toneMap: Record<KpiCardProps["tone"], { accentColor: string; glow: string }> = {
  accent: {
    accentColor: "#0f766e",
    glow: "linear-gradient(135deg, rgba(15,118,110,0.18), rgba(56,189,248,0.12))",
  },
  info: {
    accentColor: "#0f7bdc",
    glow: "linear-gradient(135deg, rgba(15,123,220,0.18), rgba(14,165,233,0.12))",
  },
  success: {
    accentColor: "#169b62",
    glow: "linear-gradient(135deg, rgba(22,155,98,0.18), rgba(34,197,94,0.12))",
  },
  warning: {
    accentColor: "#c28710",
    glow: "linear-gradient(135deg, rgba(194,135,16,0.18), rgba(234,179,8,0.12))",
  },
  danger: {
    accentColor: "#db3f4a",
    glow: "linear-gradient(135deg, rgba(219,63,74,0.18), rgba(248,113,113,0.12))",
  },
};


export function KpiCard({ title, value, footnote, tone }: KpiCardProps) {
  const style = toneMap[tone];

  return (
    <div className="metric-card" style={{ backgroundImage: style.glow }}>
      <div className="metric-label" style={{ color: style.accentColor }}>
        {title}
      </div>
      <div className="metric-value">{value}</div>
      <div className="metric-footnote">{footnote}</div>
    </div>
  );
}
