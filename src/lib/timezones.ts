export const COMMON_TIMEZONES: Array<string> = (() => {
  const defaults = [
    "Asia/Kolkata",
    "UTC",
    "America/New_York",
    "America/Chicago",
    "America/Denver",
    "America/Los_Angeles",
    "Europe/London",
    "Europe/Berlin",
    "Europe/Paris",
    "Asia/Dubai",
    "Asia/Singapore",
    "Asia/Tokyo",
    "Australia/Sydney",
  ];
  try {
    const supported = Intl.supportedValuesOf("timeZone");
    const merged = new Set([...defaults, ...supported]);
    return Array.from(merged);
  } catch {
    return defaults;
  }
})();
