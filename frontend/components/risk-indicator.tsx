type RiskIndicatorProps = {
  score: number;
  riskLevel: string;
};


function getRiskStyle(riskLevel: string) {
  if (riskLevel === "High") {
    return { color: "#db3f4a", background: "rgba(219,63,74,0.12)" };
  }
  if (riskLevel === "Moderate") {
    return { color: "#c28710", background: "rgba(194,135,16,0.12)" };
  }
  return { color: "#169b62", background: "rgba(22,155,98,0.12)" };
}


export function RiskIndicator({ score, riskLevel }: RiskIndicatorProps) {
  const meterPosition = Math.max(4, Math.min((score / 160) * 100, 98));
  const style = getRiskStyle(riskLevel);

  return (
    <>
      <div className="risk-badge" style={{ color: style.color, background: style.background }}>
        <span className="risk-dot" />
        {riskLevel} risk
      </div>
      <div className="risk-meter">
        <div className="risk-meter-thumb" style={{ left: `${meterPosition}%` }} />
      </div>
      <div className="summary-list">
        <div className="summary-item">
          <div className="summary-label">Impact score</div>
          <div className="summary-value">{score.toFixed(2)}</div>
        </div>
        <div className="summary-item">
          <div className="summary-label">Interpretation</div>
          <div className="summary-value">
            {riskLevel === "High"
              ? "The current pollutant mix indicates elevated environmental stress and requires priority attention."
              : riskLevel === "Moderate"
                ? "The city is experiencing moderate environmental pressure with room for closer monitoring."
                : "The current pollutant blend remains in the low-risk operating range."}
          </div>
        </div>
      </div>
    </>
  );
}

