-- One row per (source, stock, trading day). The source column lets a later
-- broker feed sit next to the exchange's value for cross-source checks.
CREATE TABLE stock_daily_quotes (
    source               text        NOT NULL,
    code                 text        NOT NULL,
    data_date            date        NOT NULL,
    name                 text        NOT NULL,
    open                 numeric,
    high                 numeric,
    low                  numeric,
    close                numeric,
    change               numeric,
    average              numeric,
    trading_shares       bigint      NOT NULL,
    transaction_amount   bigint      NOT NULL,
    transaction_count    bigint      NOT NULL,
    latest_bid_price     numeric,
    latest_ask_price     numeric,
    issued_shares        bigint      NOT NULL,
    next_reference_price numeric,
    next_limit_up        numeric,
    next_limit_down      numeric,
    raw                  jsonb       NOT NULL,
    fetched_at           timestamptz NOT NULL,
    PRIMARY KEY (source, code, data_date)
);

CREATE TABLE collection_runs (
    id                   bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source               text        NOT NULL,
    started_at           timestamptz NOT NULL,
    finished_at          timestamptz NOT NULL,
    succeeded            boolean     NOT NULL,
    data_date            date,
    row_count            integer,
    source_last_modified text,
    error                text
);
