import pandas as pd
from pathlib import Path


RAW_DATA_PATH = Path("data/raw/T_T100D_SEGMENT_ALL_CARRIER.csv")
PROCESSED_DATA_PATH = Path("data/processed/processed_routes.csv")


def load_raw_data():
    df = pd.read_csv(RAW_DATA_PATH)
    return df


def clean_data(df):
    df = df[df["DEPARTURES_PERFORMED"] > 0]
    df = df[df["SEATS"] > 0]
    df = df[df["PASSENGERS"] >= 0]
    df = df[df["DISTANCE"] > 0]
    df = df[df["ORIGIN"] != df["DEST"]]
    return df


def aggregate_routes(df):
    grouped = df.groupby(
        ["UNIQUE_CARRIER", "ORIGIN", "DEST"],
        as_index=False
    ).agg(
        {
            "PASSENGERS": "sum",
            "SEATS": "sum",
            "DEPARTURES_PERFORMED": "sum",
            "DISTANCE": "mean"
        }
    )

    return grouped


def create_bidirectional_route(row):
    airports = sorted([row["ORIGIN"], row["DEST"]])
    return f"{airports[0]}-{airports[1]}"


def compute_metrics(df):
    df["load_factor"] = df["PASSENGERS"] / df["SEATS"]

    df["passengers_per_departure"] = (
        df["PASSENGERS"] / df["DEPARTURES_PERFORMED"]
    )

    df["seats_per_departure"] = (
        df["SEATS"] / df["DEPARTURES_PERFORMED"]
    )

    df["route"] = df["ORIGIN"] + "-" + df["DEST"]
    df["route_pair"] = df.apply(create_bidirectional_route, axis=1)

    return df


def categorize_distance(df):
    def bucket(distance):
        if distance < 500:
            return "short_haul"
        elif distance < 1500:
            return "medium_haul"
        else:
            return "long_haul"

    df["distance_category"] = df["DISTANCE"].apply(bucket)

    return df


def save_processed_data(df):
    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_DATA_PATH, index=False)


def run_pipeline():
    df = load_raw_data()
    df = clean_data(df)
    df = aggregate_routes(df)
    df = compute_metrics(df)
    df = categorize_distance(df)

    save_processed_data(df)

    print("Pipeline completed.")
    print(f"Processed dataset saved to: {PROCESSED_DATA_PATH}")
    print(f"Total processed rows: {len(df)}")


if __name__ == "__main__":
    run_pipeline()