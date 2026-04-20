export type PollutantSnapshot = {
  pollutant: string;
  value: number;
  timestamp: string;
};

export type ImpactResponse = {
  city: string;
  score: number;
  risk_level: string;
  current_pollution_level: number;
  calculated_at: string;
  pollutant_breakdown: PollutantSnapshot[];
};

export type TopPollutedCity = {
  city: string;
  score: number;
  risk_level: string;
  calculated_at: string;
};

export type TopPollutedResponse = {
  cities: TopPollutedCity[];
};

export type TrendPoint = {
  pollutant: string;
  value: number;
  timestamp: string;
  is_anomaly: boolean;
};

export type TrendResponse = {
  city: string;
  points: TrendPoint[];
};

export type CitiesResponse = {
  cities: string[];
};
