refactor(api)!: return prices as integer cents

Clients added up float prices, and some order totals came out a cent
off. Integer cents add up exactly, so the API now leaves formatting to
the client.

BREAKING-CHANGE: `price` is now an integer number of cents; divide by 100 for the old value
Refs: #57
Reviewed-by: Alice
