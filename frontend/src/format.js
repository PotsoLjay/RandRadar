const zarFormat = new Intl.NumberFormat("en-ZA", {
  style: "currency",
  currency: "ZAR",
  maximumFractionDigits: 0,
});
const zarExact = new Intl.NumberFormat("en-ZA", {
  style: "currency",
  currency: "ZAR",
});

export const zar = (value) => zarFormat.format(Number(value));
export const zarCents = (value) => zarExact.format(Number(value));

export function monthLabel(key) {
  const [year, month] = key.split("-").map(Number);
  return new Date(year, month - 1, 1).toLocaleString("en-ZA", {
    month: "short",
    year: "numeric",
  });
}
