"""What a careful reader extracts from each replay reply.

The tests use these in place of a live model call, so the specialists' own logic
(validation, date arithmetic, ranking, the action choice) is what is under test.
Each entry is keyed by the reply's client_message_id.
"""

READINGS = {
    "alpha-dispatch": {"claims": [
        {"excerpt": "Friday means dispatch from our factory for CH-01", "kind": "factory_dispatch", "unit": "CH-01",
         "date_text": "Friday", "qualifier": "reported"},
        {"excerpt": "We are targeting arrival on Monday 7 December", "kind": "site_arrival", "unit": "CH-01",
         "date_text": "Monday 7 December", "qualifier": "targeted"},
    ]},
    "alpha-receipt": {"claims": [
        {"excerpt": "CH-01 was received on site on 7 December 2026 at 13:40 IST", "kind": "site_receipt", "unit": "CH-01",
         "date_text": "7 December 2026", "date_iso": "2026-12-07", "qualifier": "completed"},
    ]},
    "alpha-wrong": {"claims": [
        {"excerpt": "Booking T-902 confirmed for CH-02 startup on 11 December 2026 at 09:00 IST", "kind": "booking_confirmation",
         "unit": "CH-02", "about": "startup", "date_text": "11 December 2026 at 09:00 IST", "qualifier": "confirmed"},
    ]},
    "alpha-match": {"claims": [
        {"excerpt": "Booking T-903 confirmed for CH-01 startup on 11 December 2026 at 09:00 IST", "kind": "booking_confirmation",
         "unit": "CH-01", "about": "startup", "date_text": "11 December 2026 at 09:00 IST", "qualifier": "confirmed"},
    ]},
    "beta-transit": {"claims": [
        {"excerpt": "It will leave our factory on 9 December", "kind": "factory_dispatch", "unit": "AHU-07",
         "date_text": "9 December", "qualifier": "reported"},
        {"excerpt": "we expect it on site on 11 December", "kind": "site_arrival", "unit": "AHU-07",
         "date_text": "11 December", "qualifier": "targeted"},
    ]},
    "beta-slip": {"claims": [
        {"excerpt": "Arrival at site is now expected on 13 December", "kind": "site_arrival", "unit": "AHU-07",
         "date_text": "13 December", "qualifier": "targeted"},
    ]},
    "gamma-slip": {"claims": [
        {"excerpt": "Ex-works will follow on 21 January", "kind": "factory_dispatch", "unit": "SWG-3A",
         "date_text": "21 January", "qualifier": "reported"},
        {"excerpt": "delivery to site expected 25 January", "kind": "site_arrival", "unit": "SWG-3A",
         "date_text": "25 January", "qualifier": "targeted"},
    ]},
    "gamma-receipt": {"claims": [
        {"excerpt": "SWG-3A received at site on 25 January 2027 at 16:10 GST", "kind": "site_receipt", "unit": "SWG-3A",
         "date_text": "25 January 2027 at 16:10 GST", "qualifier": "completed"},
    ]},
    "gamma-other-unit": {"claims": [
        {"excerpt": "Commissioning engineer visit confirmed for UPS-B1 on 3 February 2027 at 09:00 GST", "kind": "booking_confirmation",
         "unit": "UPS-B1", "about": "Commissioning engineer visit", "date_text": "3 February 2027 at 09:00 GST", "qualifier": "confirmed"},
    ]},
    "gamma-wrong-time": {"claims": [
        {"excerpt": "Commissioning engineer confirmed for SWG-3A on 3 February 2027 at 10:00 GST", "kind": "booking_confirmation",
         "unit": "SWG-3A", "about": "Commissioning engineer", "date_text": "3 February 2027 at 10:00 GST", "qualifier": "confirmed"},
    ]},
    "gamma-match": {"claims": [
        {"excerpt": "the commissioning engineer for SWG-3A is confirmed for 3 February 2027 at 09:00 GST", "kind": "booking_confirmation",
         "unit": "SWG-3A", "about": "commissioning engineer", "date_text": "3 February 2027 at 09:00 GST", "qualifier": "confirmed"},
    ]},
}
