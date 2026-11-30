-- One personal watchlist (phase-one brief, assumption 5). position keeps the
-- order items were added; re-adding a removed code puts it at the end.
CREATE TABLE watchlist_items (
    code     text        PRIMARY KEY,
    position bigint      GENERATED ALWAYS AS IDENTITY UNIQUE,
    added_at timestamptz NOT NULL DEFAULT now()
);
