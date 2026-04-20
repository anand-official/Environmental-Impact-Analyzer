"use client";

import { startTransition, useEffect, useState } from "react";

import { KpiCard } from "@/components/kpi-card";
import { PollutionTrendChart } from "@/components/pollution-trend-chart";
import { RiskIndicator } from "@/components/risk-indicator";
import { TopCitiesChart } from "@/components/top-cities-chart";
import { fetchCities, fetchImpact, fetchTopPolluted, fetchTrend } from "@/lib/api";
import type { CitiesResponse, ImpactResponse, TopPollutedResponse, TrendResponse } from "@/lib/types";


export function EnvironmentalDashboard() {
  const [cities, setCities] = useState<string[]>([]);
  const [selectedCity, setSelectedCity] = useState<string>("");
  const [impact, setImpact] = useState<ImpactResponse | null>(null);
  const [trend, setTrend] = useState<TrendResponse | null>(null);
  const [topPolluted, setTopPolluted] = useState<TopPollutedResponse | null>(null);
  const [isLoadingCities, setIsLoadingCities] = useState(true);
  const [isLoadingDetails, setIsLoadingDetails] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    let isActive = true;

    async function loadCities() {
      setIsLoadingCities(true);
      setErrorMessage(null);

      try {
        const response: CitiesResponse = await fetchCities();
        if (!isActive) {
          return;
        }
        setCities(response.cities);
        if (response.cities.length > 0) {
          setSelectedCity((current) => current || response.cities[0]);
        }
      } catch (error) {
        if (!isActive) {
          return;
        }
        setErrorMessage(error instanceof Error ? error.message : "Unable to load city catalog.");
      } finally {
        if (isActive) {
          setIsLoadingCities(false);
        }
      }
    }

    loadCities();
    return () => {
      isActive = false;
    };
  }, []);

  useEffect(() => {
    let isActive = true;

    async function loadDetails(city: string) {
      setIsLoadingDetails(true);
      setErrorMessage(null);

      try {
        const [impactResponse, trendResponse, topResponse] = await Promise.all([
          fetchImpact(city),
          fetchTrend(city),
          fetchTopPolluted(10),
        ]);

        if (!isActive) {
          return;
        }

        setImpact(impactResponse);
        setTrend(trendResponse);
        setTopPolluted(topResponse);
      } catch (error) {
        if (!isActive) {
          return;
        }
        setErrorMessage(error instanceof Error ? error.message : "Unable to load environmental analytics.");
      } finally {
        if (isActive) {
          setIsLoadingDetails(false);
        }
      }
    }

    if (selectedCity) {
      loadDetails(selectedCity);
    }

    return () => {
      isActive = false;
    };
  }, [selectedCity]);

  if (isLoadingCities) {
    return (
      <main className="loader-shell">
        <div className="status-card">
          <div className="spinner" />
          <h1 className="status-title">Preparing environmental intelligence</h1>
          <p className="status-copy">
            The React dashboard is loading the live city catalog from the API and assembling the latest pollution
            analytics.
          </p>
        </div>
      </main>
    );
  }

  if (errorMessage && cities.length === 0) {
    return (
      <main className="error-shell">
        <div className="status-card">
          <h1 className="status-title">Frontend could not load data</h1>
          <p className="status-copy">{errorMessage}</p>
          <button className="retry-button" onClick={() => window.location.reload()} type="button">
            Retry dashboard
          </button>
        </div>
      </main>
    );
  }

  if (isLoadingDetails && (!impact || !trend || !topPolluted)) {
    return (
      <main className="loader-shell">
        <div className="status-card">
          <div className="spinner" />
          <h1 className="status-title">Loading city analytics</h1>
          <p className="status-copy">
            Fetching impact scores, pollutant trends, and ranking data for the selected city.
          </p>
        </div>
      </main>
    );
  }

  if (!selectedCity || !impact || !trend || !topPolluted) {
    return (
      <main className="empty-shell">
        <div className="status-card">
          <h1 className="status-title">No processed data yet</h1>
          <p className="status-copy">
            Start the data pipeline or trigger the Airflow DAG so the dashboard has measurements, trends, and impact
            scores to render.
          </p>
          <button className="retry-button" onClick={() => window.location.reload()} type="button">
            Refresh data
          </button>
        </div>
      </main>
    );
  }

  const anomalyCount = trend.points.filter((point) => point.is_anomaly).length;

  return (
    <main className="page-shell">
      <div className="page-grid">
        <section className="hero-card">
          <div className="hero-grid">
            <div>
              <div className="eyebrow">Environmental Intelligence Platform</div>
              <h1 className="hero-title">Environmental Impact Analyzer</h1>
              <p className="hero-copy">
                A modern React dashboard for live air-quality analytics powered by OpenAQ, FastAPI, PostgreSQL, and
                Airflow. Compare city pollution pressure, inspect risk levels, and track pollutant behavior through a
                responsive operational interface.
              </p>

              <div className="hero-stats">
                <div className="hero-stat">
                  <div className="hero-stat-label">Cities monitored</div>
                  <div className="hero-stat-value">{cities.length}</div>
                </div>
                <div className="hero-stat">
                  <div className="hero-stat-label">Tracked pollutants</div>
                  <div className="hero-stat-value">3</div>
                </div>
                <div className="hero-stat">
                  <div className="hero-stat-label">Trend anomalies</div>
                  <div className="hero-stat-value">{anomalyCount}</div>
                </div>
              </div>
            </div>

            <div className="hero-side">
              <div className="selector-card">
                <label className="label" htmlFor="city-select">
                  City selector
                </label>
                <select
                  id="city-select"
                  className="city-select"
                  value={selectedCity}
                  onChange={(event) => {
                    const nextCity = event.target.value;
                    startTransition(() => {
                      setSelectedCity(nextCity);
                    });
                  }}
                >
                  {cities.map((city) => (
                    <option key={city} value={city}>
                      {city}
                    </option>
                  ))}
                </select>
              </div>

              <div className="insight-card">
                <div className="label">Pipeline status</div>
                <div className="summary-value">
                  API-backed analytics are active.{" "}
                  {isLoadingDetails ? "Refreshing charts for the selected city." : "Latest city metrics are ready."}
                </div>
                {errorMessage ? <p className="status-copy">{errorMessage}</p> : null}
              </div>
            </div>
          </div>
        </section>

        <section className="dashboard-grid">
          <div className="metrics-grid">
            <KpiCard
              title="Current pollution level"
              value={impact.current_pollution_level.toFixed(2)}
              footnote="Latest combined PM2.5, CO, and NO2 snapshot"
              tone="accent"
            />
            <KpiCard
              title="Impact score"
              value={impact.score.toFixed(2)}
              footnote="Weighted formula across PM2.5, CO, and NO2"
              tone="info"
            />
            <KpiCard
              title="Risk level"
              value={impact.risk_level}
              footnote={`Calculated at ${new Date(impact.calculated_at).toLocaleString()}`}
              tone={impact.risk_level === "High" ? "danger" : impact.risk_level === "Moderate" ? "warning" : "success"}
            />
          </div>

          <div className="content-grid">
            <div className="panel-card">
              <div className="panel-heading">
                <div>
                  <div className="panel-title">Pollution Trends</div>
                  <div className="panel-subtitle">14-day pollutant history for {impact.city}</div>
                </div>
                <div className="pill">{anomalyCount} anomaly flags</div>
              </div>
              <PollutionTrendChart points={trend.points} />
            </div>

            <div className="panel-card">
              <div className="panel-heading">
                <div>
                  <div className="panel-title">Top Polluted Cities</div>
                  <div className="panel-subtitle">Latest impact ranking across monitored cities</div>
                </div>
              </div>
              <TopCitiesChart cities={topPolluted.cities} />
            </div>
          </div>

          <div className="bottom-grid">
            <div className="panel-card risk-card">
              <div className="panel-heading">
                <div>
                  <div className="panel-title">Risk Indicator</div>
                  <div className="panel-subtitle">Color-coded environmental severity for {impact.city}</div>
                </div>
              </div>
              <RiskIndicator score={impact.score} riskLevel={impact.risk_level} />
            </div>

            <div className="panel-card">
              <div className="panel-heading">
                <div>
                  <div className="panel-title">Latest Pollutant Snapshot</div>
                  <div className="panel-subtitle">Most recent normalized readings used in the score</div>
                </div>
              </div>
              <div className="snapshot-list">
                {impact.pollutant_breakdown.map((item) => (
                  <div className="snapshot-row" key={`${item.pollutant}-${item.timestamp}`}>
                    <div>
                      <strong>{item.pollutant}</strong>
                      <div className="panel-subtitle">{new Date(item.timestamp).toLocaleString()}</div>
                    </div>
                    <div className="pill">{item.value.toFixed(2)}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="bottom-grid">
            <div className="panel-card">
              <div className="panel-heading">
                <div>
                  <div className="panel-title">Operational Summary</div>
                  <div className="panel-subtitle">Quick context for the selected market</div>
                </div>
              </div>
              <div className="summary-list">
                <div className="summary-item">
                  <div className="summary-label">Selected city</div>
                  <div className="summary-value">{impact.city}</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Scoring formula</div>
                  <div className="summary-value">0.4 x PM2.5 + 0.3 x CO + 0.3 x NO2</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Risk bands</div>
                  <div className="summary-value">0-50 Low, 50-100 Moderate, 100+ High</div>
                </div>
              </div>
            </div>

            <div className="panel-card">
              <div className="panel-heading">
                <div>
                  <div className="panel-title">System Notes</div>
                  <div className="panel-subtitle">Source and pipeline status</div>
                </div>
              </div>
              <div className="summary-list">
                <div className="summary-item">
                  <div className="summary-label">Data source</div>
                  <div className="summary-value">Live OpenAQ v3 API via authenticated ingestion</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Backend</div>
                  <div className="summary-value">FastAPI analytics endpoints with PostgreSQL storage</div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">Orchestration</div>
                  <div className="summary-value">Airflow DAG scheduled every 6 hours</div>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}
