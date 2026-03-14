import pandas as pd
from pathlib import Path


PROCESSED_DATA_PATH = Path("data/processed/processed_routes.csv")


class DataService:
    def __init__(self, data_path: Path = PROCESSED_DATA_PATH):
        self.data_path = data_path
        self.df = self._load_data()

    def _load_data(self) -> pd.DataFrame:
        if not self.data_path.exists():
            raise FileNotFoundError(
                f"Processed dataset not found at: {self.data_path}"
            )

        df = pd.read_csv(self.data_path)
        return df

    def get_route_summary(self, origin: str, dest: str, carrier: str = None):
        filtered = self.df[
            (self.df["ORIGIN"].str.upper() == origin.upper()) &
            (self.df["DEST"].str.upper() == dest.upper())
        ]

        if carrier:
            filtered = filtered[
                filtered["UNIQUE_CARRIER"].str.upper() == carrier.upper()
            ]

        if filtered.empty:
            return {"error": f"No route found for {origin}-{dest}"}

        total_passengers = filtered["PASSENGERS"].sum()
        total_seats = filtered["SEATS"].sum()
        total_departures = filtered["DEPARTURES_PERFORMED"].sum()
        avg_distance = filtered["DISTANCE"].mean()

        load_factor = total_passengers / total_seats if total_seats > 0 else 0
        passengers_per_departure = (
            total_passengers / total_departures if total_departures > 0 else 0
        )
        seats_per_departure = (
            total_seats / total_departures if total_departures > 0 else 0
        )

        return {
            "route": f"{origin.upper()}-{dest.upper()}",
            "carrier": carrier.upper() if carrier else "ALL",
            "records_found": len(filtered),
            "total_passengers": int(total_passengers),
            "total_seats": int(total_seats),
            "total_departures": float(total_departures),
            "average_distance": round(avg_distance, 2),
            "load_factor": round(load_factor, 4),
            "passengers_per_departure": round(passengers_per_departure, 2),
            "seats_per_departure": round(seats_per_departure, 2),
        }

    def compare_routes(self, route1: str, route2: str):
        try:
            origin1, dest1 = route1.upper().split("-")
            origin2, dest2 = route2.upper().split("-")
        except ValueError:
            return {
                "error": (
                    "Routes must be in the format ORIGIN-DEST, "
                    "for example PHX-LAX"
                )
            }

        summary1 = self.get_route_summary(origin1, dest1)
        summary2 = self.get_route_summary(origin2, dest2)

        return {
            "route_1": summary1,
            "route_2": summary2,
        }

    def get_top_routes_by_passengers(self, n: int = 10):
        top_df = (
            self.df.groupby(["route"], as_index=False)
            .agg(
                {
                    "PASSENGERS": "sum",
                    "SEATS": "sum",
                    "DEPARTURES_PERFORMED": "sum",
                    "DISTANCE": "mean",
                }
            )
            .sort_values("PASSENGERS", ascending=False)
            .head(n)
        )

        top_df["load_factor"] = top_df["PASSENGERS"] / top_df["SEATS"]
        top_df["passengers_per_departure"] = (
            top_df["PASSENGERS"] / top_df["DEPARTURES_PERFORMED"]
        )

        return top_df.to_dict(orient="records")

    def get_low_load_factor_routes(
        self,
        n: int = 10,
        min_departures: int = 10,
        min_passengers: int = 100
    ):
        grouped = (
            self.df.groupby(["route"], as_index=False)
            .agg(
                {
                    "PASSENGERS": "sum",
                    "SEATS": "sum",
                    "DEPARTURES_PERFORMED": "sum",
                    "DISTANCE": "mean",
                }
            )
        )

        grouped = grouped[
            (grouped["DEPARTURES_PERFORMED"] >= min_departures) &
            (grouped["PASSENGERS"] >= min_passengers)
        ].copy()

        grouped["load_factor"] = grouped["PASSENGERS"] / grouped["SEATS"]
        grouped["passengers_per_departure"] = (
            grouped["PASSENGERS"] / grouped["DEPARTURES_PERFORMED"]
        )
        grouped["seats_per_departure"] = (
            grouped["SEATS"] / grouped["DEPARTURES_PERFORMED"]
        )

        result = grouped.sort_values("load_factor", ascending=True).head(n)

        return result.to_dict(orient="records")

    def get_network_summary(self):
        total_routes = self.df["route"].nunique()
        total_carriers = self.df["UNIQUE_CARRIER"].nunique()
        total_passengers = self.df["PASSENGERS"].sum()
        total_seats = self.df["SEATS"].sum()
        total_departures = self.df["DEPARTURES_PERFORMED"].sum()
        avg_load_factor = total_passengers / total_seats if total_seats > 0 else 0

        busiest_route_df = (
            self.df.groupby("route", as_index=False)["PASSENGERS"]
            .sum()
            .sort_values("PASSENGERS", ascending=False)
            .head(1)
        )

        lowest_load_df = (
            self.df.groupby("route", as_index=False)
            .agg(
                {
                    "PASSENGERS": "sum",
                    "SEATS": "sum",
                    "DEPARTURES_PERFORMED": "sum",
                }
            )
        )

        lowest_load_df = lowest_load_df[
            (lowest_load_df["DEPARTURES_PERFORMED"] >= 10) &
            (lowest_load_df["PASSENGERS"] >= 100)
        ].copy()

        lowest_load_df["load_factor"] = (
            lowest_load_df["PASSENGERS"] / lowest_load_df["SEATS"]
        )

        lowest_load_df = lowest_load_df.sort_values(
            "load_factor", ascending=True
        ).head(1)

        return {
            "total_routes": int(total_routes),
            "total_carriers": int(total_carriers),
            "total_passengers": int(total_passengers),
            "total_seats": int(total_seats),
            "total_departures": float(total_departures),
            "average_load_factor": round(avg_load_factor, 4),
            "busiest_route": (
                busiest_route_df.iloc[0]["route"]
                if not busiest_route_df.empty else None
            ),
            "busiest_route_passengers": (
                int(busiest_route_df.iloc[0]["PASSENGERS"])
                if not busiest_route_df.empty else None
            ),
            "lowest_load_factor_route": (
                lowest_load_df.iloc[0]["route"]
                if not lowest_load_df.empty else None
            ),
            "lowest_load_factor_value": (
                round(lowest_load_df.iloc[0]["load_factor"], 4)
                if not lowest_load_df.empty else None
            ),
        }