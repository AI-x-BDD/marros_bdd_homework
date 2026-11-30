import type { Indicators } from "./api";

/** A bar's indicators before there is enough history for any of them. */
export const noIndicators: Indicators = {
  ma5: null,
  ma10: null,
  ma20: null,
  bias5: null,
  bias10: null,
  k: null,
  d: null,
  dif: null,
  macd: null,
  osc: null,
};
