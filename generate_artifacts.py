"""Generate deterministic gold observations and a SQLite BI datamart."""

import csv
import random
import sqlite3


DATABASE_PATH = "bi_solution/evoqual_datamart.db"
OBSERVATIONS_PATH = "data/gold/observations.csv"
SCHEMA_PATH = "bi_solution/ddl_star_schema.sql"
OBSERVATION_FIELDS = (
    "record_id",
    "timestamp_utc",
    "modality",
    "source",
    "entity_id",
    "numeric_value",
    "quality_score",
    "quality_pass",
)
VIEWS = ("M1", "M2", "M3")


def create_observations():
    random.seed(42)
    modalities = ("audio", "text", "video", "sensor")
    sources = ("source_a", "source_b", "source_c")
    entities = tuple("entity_{:03d}".format(index) for index in range(1, 21))
    observations = []

    for index in range(120):
        day = index % 28 + 1
        hour = index % 24
        minute = index % 60
        score = round(random.random(), 4)
        observations.append(
            {
                "record_id": "obs_{:04d}".format(index + 1),
                "timestamp_utc": "2025-01-{:02d}T{:02d}:{:02d}:00Z".format(
                    day, hour, minute
                ),
                "modality": random.choice(modalities),
                "source": random.choice(sources),
                "entity_id": random.choice(entities),
                "numeric_value": round(random.uniform(0, 100), 4),
                "quality_score": score,
                "quality_pass": int(score >= 0.8),
            }
        )
    return observations


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_datamart(observations):
    with open(SCHEMA_PATH, encoding="utf-8") as schema_file:
        schema = schema_file.read()

    connection = sqlite3.connect(DATABASE_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)
        with connection:
            connection.execute("DELETE FROM fact_multimodal_observation")
            connection.execute("DELETE FROM dim_time")
            connection.execute("DELETE FROM dim_modality")
            connection.execute("DELETE FROM dim_source")
            connection.execute("DELETE FROM dim_entity")

            dates = sorted({row["timestamp_utc"][:10] for row in observations})
            modalities = sorted({row["modality"] for row in observations})
            sources = sorted({row["source"] for row in observations})
            entities = sorted({row["entity_id"] for row in observations})

            time_keys = {}
            for date_value in dates:
                year = int(date_value[:4])
                month = int(date_value[5:7])
                day = int(date_value[8:10])
                time_key = int(date_value.replace("-", ""))
                time_keys[date_value] = time_key
                connection.execute(
                    "INSERT INTO dim_time "
                    "(time_key, timestamp_utc, date_value, year, quarter, month, day) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        time_key,
                        date_value + "T00:00:00Z",
                        date_value,
                        year,
                        (month - 1) // 3 + 1,
                        month,
                        day,
                    ),
                )

            dimension_keys = {}
            for table, field, values in (
                ("dim_modality", "modality_name", modalities),
                ("dim_source", "source_name", sources),
                ("dim_entity", "entity_id", entities),
            ):
                dimension_keys[table] = {}
                for key, value in enumerate(values, 1):
                    connection.execute(
                        "INSERT INTO {} ({} , {}) VALUES (?, ?)".format(
                            table,
                            table.replace("dim_", "") + "_key",
                            field,
                        ),
                        (key, value),
                    )
                    dimension_keys[table][value] = key

            fact_rows = []
            for row in observations:
                date_value = row["timestamp_utc"][:10]
                fact_rows.append(
                    (
                        time_keys[date_value],
                        dimension_keys["dim_modality"][row["modality"]],
                        dimension_keys["dim_source"][row["source"]],
                        dimension_keys["dim_entity"][row["entity_id"]],
                        row["record_id"],
                        row["numeric_value"],
                        row["quality_score"],
                        row["quality_pass"],
                        "2025-01-01T00:00:00Z",
                    )
                )
            connection.executemany(
                "INSERT INTO fact_multimodal_observation "
                "(time_key, modality_key, source_key, entity_key, record_id, "
                "numeric_value, quality_score, quality_pass, loaded_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                fact_rows,
            )

        for view_name in VIEWS:
            cursor = connection.execute(
                "SELECT * FROM {} ORDER BY 1, 2".format(view_name)
            )
            fields = [column[0] for column in cursor.description]
            with open(
                "bi_solution/{}.csv".format(view_name),
                "w",
                newline="",
                encoding="utf-8",
            ) as output_file:
                writer = csv.writer(output_file)
                writer.writerow(fields)
                writer.writerows(cursor.fetchall())
    finally:
        connection.close()


def main():
    observations = create_observations()
    write_csv(OBSERVATIONS_PATH, OBSERVATION_FIELDS, observations)
    load_datamart(observations)
    print(
        "Generated {} observations, {} datamart, and {} BI view exports.".format(
            len(observations), DATABASE_PATH, len(VIEWS)
        )
    )


if __name__ == "__main__":
    main()
