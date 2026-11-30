-- One row per (source, index, trading day). TWSE returns the whole month each
-- time, so most days arrive many times; the upsert keeps one row per day.
CREATE TABLE index_daily_bars (
    source     text        NOT NULL,
    index_code text        NOT NULL,
    data_date  date        NOT NULL,
    open       numeric     NOT NULL,
    high       numeric     NOT NULL,
    low        numeric     NOT NULL,
    close      numeric     NOT NULL,
    raw        jsonb       NOT NULL,
    fetched_at timestamptz NOT NULL,
    PRIMARY KEY (source, index_code, data_date)
);
