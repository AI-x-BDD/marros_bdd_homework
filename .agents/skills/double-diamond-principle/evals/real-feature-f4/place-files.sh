#!/usr/bin/env bash
# Builds a small stock-watch repo where F1-F3 are done, with one commit per step on main.
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q -b main
export GIT_AUTHOR_NAME="stock-watch dev" GIT_AUTHOR_EMAIL="dev@example.com"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
commit() {
  local date="$1" msg="$2"; shift 2
  git add -- "$@"
  GIT_AUTHOR_DATE="$date" GIT_COMMITTER_DATE="$date" git commit -q -m "$msg"
}
S=stock-watch
commit "2026-11-30T10:00:00+08:00" "docs(stock-watch): define what the first stage builds

The stage brief fixes scope before any feature starts, so each feature
only settles what is still open for itself." \
  .gitignore README.md CONTRIBUTING.md $S/docs
commit "2026-12-01T10:00:00+08:00" "feat(stock-watch): collect OTC daily quotes after the close

The TPEx OpenAPI only serves the latest day, so every day not stored is
lost. Saving by data date lets the job run several times after the close." \
  $S/build.sh $S/stockwatch/__init__.py $S/stockwatch/store.py $S/stockwatch/tpex.py \
  $S/tests/__init__.py $S/tests/test_tpex.py "$S/features/F1-每天收上櫃股票的盤後行情.feature"
commit "2026-12-02T10:00:00+08:00" "feat(stock-watch): collect the TAIEX daily OHLC

The candle page needs the index next to the stocks; TWSE serves the
current month, so one run also fills the days already passed." \
  $S/stockwatch/twse_index.py $S/stockwatch/collect.py $S/tests/test_twse_index.py \
  "$S/features/F2-每天收加權指數的開高低收.feature"
commit "2026-12-03T10:00:00+08:00" "feat(stock-watch): show daily candles for OTC stocks and the TAIEX

First time the stored data reaches a page; the indicators in F4-F6 are
drawn on top of these candles." \
  $S/stockwatch/kline.py $S/stockwatch/web.py $S/web $S/testdata $S/scripts \
  $S/tests/support.py $S/tests/test_kline.py $S/tests/test_web.py "$S/features/F3-日K線頁.feature"
test -z "$(git status --porcelain)"
